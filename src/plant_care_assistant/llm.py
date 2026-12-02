"""Chat model factory supporting both Anthropic and OpenAI.

Select the provider/model with the LLM_MODEL env var, formatted
"<provider>:<model>", e.g. "anthropic:claude-sonnet-5-5" or "openai:gpt-4o-mini".
The matching API key (ANTHROPIC_API_KEY or OPENAI_API_KEY) must be set.
"""

import os

from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel

DEFAULT_MODEL = "anthropic:claude-sonnet-5-5"


def get_chat_model(model: str | None = None, **kwargs) -> BaseChatModel:
    return init_chat_model(model or os.getenv("LLM_MODEL", DEFAULT_MODEL), **kwargs)
