import warnings
from functools import lru_cache
from pathlib import Path

warnings.filterwarnings(
    "ignore",
    message=r"`langchain-community` is being sunset.*",
    category=DeprecationWarning,
)

from langchain_core.documents import Document
from langchain_core.tools import tool
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.retrievers import BM25Retriever
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pptx import Presentation


def _validate_file(file_path: str) -> Path:
    path = Path(file_path).expanduser()
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    if path.suffix.lower() not in {".pdf", ".pptx"}:
        raise ValueError("Only .pdf and .pptx files are supported.")
    return path


def _split_documents(documents: list[Document]) -> tuple[Document, ...]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
    )
    return tuple(splitter.split_documents(documents))


@lru_cache(maxsize=8)
def _load_pdf_chunks(file_path: str) -> tuple[Document, ...]:
    path = _validate_file(file_path)
    loader = PyPDFLoader(str(path))
    docs = loader.load()
    return _split_documents(docs)


@lru_cache(maxsize=8)
def _load_ppt_chunks(file_path: str) -> tuple[Document, ...]:
    path = _validate_file(file_path)
    presentation = Presentation(str(path))
    docs: list[Document] = []

    for slide_index, slide in enumerate(presentation.slides, start=1):
        parts: list[str] = []
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text = shape.text.strip()
                if text:
                    parts.append(text.replace("\r", " ").replace("\n", " "))
        if parts:
            docs.append(
                Document(
                    page_content="\n".join(parts),
                    metadata={"slide": slide_index},
                )
            )

    return _split_documents(docs)


def _format_documents(documents: list[Document], label: str) -> str:
    if not documents:
        return "No relevant content found."

    lines: list[str] = []
    for index, doc in enumerate(documents, start=1):
        source_id = doc.metadata.get(label, "unknown")
        content = doc.page_content.strip().replace("\n", " ")
        lines.append(f"[{label} {source_id} | hit {index}] {content}")
    return "\n".join(lines)


def _search_documents(chunks: tuple[Document, ...], query: str, label: str) -> str:
    retriever = BM25Retriever.from_documents(list(chunks), k=4)
    results = retriever.invoke(query)
    return _format_documents(results, label)


@tool
def inspect_document(file_path: str) -> str:
    """Inspect a local PDF or PowerPoint file and return a quick overview."""
    path = _validate_file(file_path)

    if path.suffix.lower() == ".pdf":
        chunks = _load_pdf_chunks(str(path))
        preview = _format_documents(list(chunks[:3]), "page")
        return (
            f"Document type: PDF\n"
            f"File: {path.name}\n"
            f"Chunks indexed: {len(chunks)}\n"
            f"Preview:\n{preview}"
        )

    chunks = _load_ppt_chunks(str(path))
    preview = _format_documents(list(chunks[:3]), "slide")
    return (
        f"Document type: PowerPoint\n"
        f"File: {path.name}\n"
        f"Chunks indexed: {len(chunks)}\n"
        f"Preview:\n{preview}"
    )


@tool
def search_pdf(file_path: str, query: str) -> str:
    """Search a local PDF for content relevant to a question or summary request."""
    path = _validate_file(file_path)
    if path.suffix.lower() != ".pdf":
        raise ValueError("search_pdf only supports .pdf files.")
    return _search_documents(_load_pdf_chunks(str(path)), query, "page")


@tool
def search_ppt(file_path: str, query: str) -> str:
    """Search a local PowerPoint file for content relevant to a question or summary request."""
    path = _validate_file(file_path)
    if path.suffix.lower() != ".pptx":
        raise ValueError("search_ppt only supports .pptx files.")
    return _search_documents(_load_ppt_chunks(str(path)), query, "slide")
