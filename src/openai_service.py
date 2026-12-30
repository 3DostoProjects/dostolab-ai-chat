# DostoLab AI Chat: integração com a OpenAI
# Dostoiewsky Carvalho | DostoLab Tecnologia LTDA | https://dostolab.com.br
# Licença: veja o arquivo LICENSE

from __future__ import annotations

from typing import Iterable

from openai import OpenAI


class OpenAIServiceError(Exception):
    """Erro específico para integração com OpenAI."""


def _client(api_key: str) -> OpenAI:
    if not api_key.strip():
        raise OpenAIServiceError("API Key ausente.")
    return OpenAI(api_key=api_key.strip())


def generate_response_text(api_key: str, model: str, system_prompt: str, input_text: str) -> str:
    """Consulta a Responses API e devolve o texto completo."""
    try:
        response = _client(api_key).responses.create(
            model=model,
            instructions=system_prompt,
            input=input_text,
        )
    except Exception as exc:  # noqa: BLE001
        raise OpenAIServiceError(f"Falha ao consultar a OpenAI: {exc}") from exc

    output = (getattr(response, "output_text", "") or "").strip()
    if not output:
        raise OpenAIServiceError("A OpenAI retornou uma resposta vazia.")
    return output


def stream_response_text(api_key: str, model: str, system_prompt: str, input_text: str) -> Iterable[str]:
    """
    Faz streaming de texto usando a Responses API.
    Se a SDK não entregar deltas legíveis, o app faz fallback para a chamada normal.
    """
    try:
        stream = _client(api_key).responses.create(
            model=model,
            instructions=system_prompt,
            input=input_text,
            stream=True,
        )
    except Exception as exc:  # noqa: BLE001
        raise OpenAIServiceError(f"Falha ao iniciar streaming: {exc}") from exc

    try:
        for event in stream:
            event_type = getattr(event, "type", "")
            if event_type == "response.output_text.delta":
                delta = getattr(event, "delta", "")
                if delta:
                    yield delta
    except Exception as exc:  # noqa: BLE001
        raise OpenAIServiceError(f"Erro durante o streaming: {exc}") from exc


def generate_summary_text(api_key: str, model: str, input_text: str) -> str:
    """Gera um resumo compacto de histórico antigo para reduzir contexto enviado."""
    instructions = (
        "Você resume histórico de conversa técnica. "
        "Produza um resumo curto, confiável e útil para continuidade futura. "
        "Inclua decisões, requisitos, erros relevantes, arquivos citados e pendências."
    )
    return generate_response_text(
        api_key=api_key,
        model=model,
        system_prompt=instructions,
        input_text=input_text,
    )


def create_embeddings(api_key: str, embedding_model: str, texts: list[str]) -> list[list[float]]:
    """Gera embeddings em lote."""
    if not texts:
        return []
    try:
        response = _client(api_key).embeddings.create(
            model=embedding_model,
            input=texts,
        )
    except Exception as exc:  # noqa: BLE001
        raise OpenAIServiceError(f"Falha ao gerar embeddings: {exc}") from exc

    return [item.embedding for item in response.data]
