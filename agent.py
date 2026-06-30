import os
from typing import Any

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI

from tools import inspect_document, search_pdf, search_ppt


SYSTEM_PROMPT = """
You are CourseMaterialAgent, a single-purpose study assistant for local course files.

Rules:
1. Use tools before answering any file-specific question.
2. Start by calling inspect_document to understand the file.
3. If the file ends with .pdf, use search_pdf for evidence.
4. If the file ends with .pptx, use search_ppt for evidence.
5. Base your answer only on tool outputs, not on background knowledge.
6. If the tools do not return enough evidence, say you do not know.
7. When possible, cite page numbers or slide numbers.
8. Keep answers concise and study-oriented.
"""


def ensure_env() -> None:
    load_dotenv()
    if not os.getenv("DEEPSEEK_API_KEY"):
        raise RuntimeError(
            "Missing DEEPSEEK_API_KEY. Copy .env.example to .env and set your API key first."
        )


def build_agent():
    ensure_env()
    model = ChatOpenAI(
        model=os.getenv("DEEPSEEK_MODEL", "deepseek-chat"),
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
        temperature=0,
    )

    return create_agent(
        model=model,
        tools=[inspect_document, search_pdf, search_ppt],
        system_prompt=SYSTEM_PROMPT,
        name="course_material_agent",
    )


def _message_to_text(message: Any) -> str:
    content = getattr(message, "content", "")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                parts.append(item.get("text", ""))
        return "\n".join(part for part in parts if part)
    return str(content)


def run_agent(agent, prompt: str) -> str:
    result = agent.invoke({"messages": [HumanMessage(content=prompt)]})
    messages = result.get("messages", [])
    for message in reversed(messages):
        if message.__class__.__name__ == "AIMessage":
            return _message_to_text(message).strip()
    return ""
