# DostoLab AI Chat: configurações
# Dostoiewsky Carvalho | DostoLab Tecnologia LTDA | https://dostolab.com.br
# Licença: veja o arquivo LICENSE

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

APP_NAME = "DostoLab AI Chat"
APP_SUBTITLE = "Chat técnico com OpenAI, Streamlit, SQLite, busca semântica e exportação avançada."

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "dostolab_ai_chat.db"

DEFAULT_CHAT_MODELS = [
    "gpt-4.1",
    "gpt-5.4-thinking",
    "gpt-5.4",
    "gpt-5.4-mini",
    "gpt-5.3",
    "gpt-4.1-mini",
]

DEFAULT_EMBEDDING_MODEL = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
EXPORT_FORMATS = ["txt", "md", "json", "yaml", "pdf"]
EXPORT_SCOPE_OPTIONS = ["Conversa atual", "Todo o histórico"]


def get_env_api_key() -> str:
    """Lê a API key do ambiente, se existir."""
    return os.getenv("OPENAI_API_KEY", "").strip()


def get_env_default_model() -> str:
    """Lê o modelo padrão do ambiente."""
    return os.getenv("DEFAULT_OPENAI_MODEL", DEFAULT_CHAT_MODELS[0]).strip()


def get_env_default_profile() -> str:
    """Lê o perfil de prompt padrão do ambiente."""
    return os.getenv("DEFAULT_PROMPT_PROFILE", "Programação Python").strip() or "Programação Python"
