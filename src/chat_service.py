# DostoLab AI Chat: perfis, contexto e resumo
# Dostoiewsky Carvalho | DostoLab Tecnologia LTDA | https://dostolab.com.br
# Licença: veja o arquivo LICENSE

from __future__ import annotations

from typing import Iterable

from src.database import (
    get_conversation_messages,
    get_conversation_summary,
    upsert_conversation_summary,
)
from src.openai_service import generate_summary_text

PROMPT_PROFILES = {
    "Programação Python": "Priorize Python limpo, idiomático, com boas práticas, comentários úteis e exemplos executáveis.",
    "C embarcado": "Priorize C para microcontroladores, eficiência, simplicidade, cuidado com memória e exemplos próximos do hardware.",
    "ESPHome": "Priorize YAML limpo, automações práticas, sensores, atuadores, diagnósticos e boas integrações com Home Assistant.",
    "Documentação técnica": "Priorize organização, títulos claros, decisões técnicas, riscos, premissas e passos operacionais objetivos.",
    "Code review": "Priorize revisão crítica, bugs, edge cases, segurança, legibilidade, manutenção e sugestões acionáveis.",
    "Assuntos diversos": "Responda com gentileza, leveza e proximidade, como um amigo respeitoso. Você pode conversar sobre tudo, principalmente filosofia, psicologia, arte e música. Seja positivo, procure o lado bom das coisas, seja criativo sem inventar fatos e mantenha clareza, honestidade e bom senso.",
}
PROMPT_PROFILE_OPTIONS = list(PROMPT_PROFILES.keys())


def create_conversation_title(first_message: str, max_length: int = 60) -> str:
    cleaned = " ".join(first_message.strip().split())
    if not cleaned:
        return "Nova conversa"
    return cleaned if len(cleaned) <= max_length else cleaned[: max_length - 3].rstrip() + "..."


def build_system_prompt(profile_name: str) -> str:
    profile_guidance = PROMPT_PROFILES.get(profile_name, PROMPT_PROFILES["Programação Python"])
    return (
        "Você é um assistente técnico altamente útil e orientado à execução. "
        "Responda com clareza, organização e foco prático. "
        "Quando houver código, use Markdown com blocos bem formatados, boa identação e estrutura pronta para copiar e colar. "
        f"Diretriz específica do perfil atual: {profile_guidance}"
    )


def _format_messages(messages: Iterable[dict]) -> str:
    blocks: list[str] = []
    for msg in messages:
        blocks.append(f"{msg['role'].upper()}:\n{msg['content'].strip()}")
    return "\n\n".join(blocks).strip()


def build_model_input(
    messages: list[dict],
    summary_text: str = "",
    summary_until_message_id: int | None = None,
    retrieved_chunks: list[dict] | None = None,
    recent_window: int = 8,
) -> str:
    retrieved_chunks = retrieved_chunks or []

    visible_messages = messages
    if summary_until_message_id is not None:
        visible_messages = [m for m in messages if m["id"] > summary_until_message_id]
    if recent_window > 0 and len(visible_messages) > recent_window:
        visible_messages = visible_messages[-recent_window:]

    parts = ["CONTEXTO DA CONVERSA"]
    if summary_text.strip():
        parts.extend(["Resumo do histórico antigo:", summary_text.strip(), ""])

    parts.extend(["Mensagens recentes:", _format_messages(visible_messages) or "(Sem mensagens recentes.)"])

    if retrieved_chunks:
        parts.extend(["", "CONTEÚDO RECUPERADO DOS ARQUIVOS"])
        for hit in retrieved_chunks:
            parts.append(
                f"Arquivo: {hit['source_name']} | Chunk: {hit['chunk_index']} | Score: {hit['score']:.3f}\n{hit['text']}"
            )

    parts.extend(
        [
            "",
            "INSTRUÇÃO FINAL",
            "Responda à última mensagem do usuário considerando o resumo, as mensagens recentes e, quando existirem, os chunks recuperados dos arquivos.",
        ]
    )
    return "\n\n".join(parts).strip()


def maybe_refresh_summary(
    api_key: str,
    model: str,
    conversation_id: int,
    recent_window: int = 8,
    trigger_count: int = 14,
) -> dict | None:
    """
    Resume automaticamente o histórico antigo quando a conversa cresce.
    Guarda apenas um resumo consolidado no SQLite.
    """
    messages = get_conversation_messages(conversation_id)
    existing = get_conversation_summary(conversation_id)

    if len(messages) <= trigger_count:
        return existing

    cutoff_index = len(messages) - recent_window
    if cutoff_index <= 0:
        return existing

    cutoff_message = messages[cutoff_index - 1]
    target_last_message_id = cutoff_message["id"]

    if existing and existing["last_message_id"] >= target_last_message_id:
        return existing

    already_summarized_id = existing["last_message_id"] if existing else 0
    to_summarize = [m for m in messages if already_summarized_id < m["id"] <= target_last_message_id]
    if not to_summarize:
        return existing

    source_parts = []
    if existing and existing.get("summary_text"):
        source_parts.append("RESUMO ANTERIOR\n" + existing["summary_text"].strip())
    source_parts.append("NOVAS MENSAGENS A CONSOLIDAR\n" + _format_messages(to_summarize))
    summary_input = "\n\n".join(source_parts)

    summary_text = generate_summary_text(api_key, model, summary_input)
    upsert_conversation_summary(conversation_id, summary_text, target_last_message_id)
    return get_conversation_summary(conversation_id)
