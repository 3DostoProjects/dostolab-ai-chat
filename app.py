# DostoLab AI Chat: tela principal
# Dostoiewsky Carvalho | DostoLab Tecnologia LTDA | https://dostolab.com.br
# Licença: veja o arquivo LICENSE

from __future__ import annotations

from datetime import date

import streamlit as st

from src.chat_service import (
    PROMPT_PROFILE_OPTIONS,
    build_model_input,
    build_system_prompt,
    create_conversation_title,
    maybe_refresh_summary,
)
from src.config import (
    APP_NAME,
    APP_SUBTITLE,
    DEFAULT_CHAT_MODELS,
    DEFAULT_EMBEDDING_MODEL,
    EXPORT_FORMATS,
    EXPORT_SCOPE_OPTIONS,
    get_env_api_key,
    get_env_default_model,
    get_env_default_profile,
)
from src.database import (
    create_conversation,
    delete_all_data,
    delete_conversation,
    get_conversation_messages,
    get_database_stats,
    init_db,
    list_conversations,
    save_message,
    search_history,
    update_conversation_title,
)
from src.export_service import build_export_bytes, get_export_filename
from src.file_reader import process_uploaded_files
from src.openai_service import OpenAIServiceError, generate_response_text, stream_response_text
from src.ui import (
    inject_custom_css,
    render_badges_bar,
    render_empty_state,
    render_header,
    render_metric_cards,
    render_sidebar_section_title,
    render_status_banner,
)
from src.vector_search import RetrievalResult, build_index_if_needed, retrieve_relevant_chunks


st.set_page_config(
    page_title=APP_NAME,
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded",
)


def ensure_state() -> None:
    """Inicializa os estados persistidos na sessão do Streamlit."""
    defaults = {
        "active_conversation_id": None,
        "manual_api_key": "",
        "selected_model": get_env_default_model(),
        "custom_model": "",
        "prompt_profile": get_env_default_profile(),
        "streaming_enabled": True,
        "semantic_search_enabled": True,
        "auto_summary_enabled": True,
        "show_debug_panels": False,
        "recent_messages_window": 8,
        "summary_trigger_messages": 14,
        "retrieval_top_k": 4,
        "embedding_model": DEFAULT_EMBEDDING_MODEL,
        "confirm_reset_nonce": 0,
        "confirm_delete_conversation_nonce": 0,
        "conversation_title_editor_conversation_id": None,
        "conversation_title_editor_nonce": 0,
        "search_term": "",
        "search_model": "Todos",
        "search_date_from": None,
        "search_date_to": None,
        "search_results": [],
        "file_state": {
            "signature": None,
            "documents": [],
            "chunks": [],
            "reports": [],
            "index": [],
            "indexed_signature": None,
            "index_error": "",
        },
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def get_selected_model() -> str:
    """Retorna o modelo efetivamente selecionado pelo usuário."""
    selected = st.session_state.selected_model
    if selected == "Outro (digitar manualmente)":
        custom = st.session_state.custom_model.strip()
        return custom or get_env_default_model()
    return selected


def _sync_file_state(api_key: str, uploaded_files: list | None) -> tuple[list[dict], list[dict], list[dict], str]:
    """
    Processa arquivos enviados e, se possível, constrói/atualiza o índice vetorial.
    Retorna documents, chunks, reports, index_error.
    """
    file_state = st.session_state.file_state
    documents, chunks, reports, signature = process_uploaded_files(uploaded_files)

    if signature != file_state.get("signature"):
        file_state.update(
            {
                "signature": signature,
                "documents": documents,
                "chunks": chunks,
                "reports": reports,
                "index": [],
                "indexed_signature": None,
                "index_error": "",
            }
        )

    if not chunks:
        return file_state["documents"], file_state["chunks"], file_state["reports"], file_state["index_error"]

    if st.session_state.semantic_search_enabled and api_key.strip():
        try:
            index = build_index_if_needed(
                api_key=api_key,
                embedding_model=st.session_state.embedding_model,
                chunks=file_state["chunks"],
                current_signature=file_state["signature"],
                indexed_signature=file_state.get("indexed_signature"),
                current_index=file_state.get("index", []),
            )
            file_state["index"] = index
            file_state["indexed_signature"] = file_state["signature"]
            file_state["index_error"] = ""
        except Exception as exc:  # noqa: BLE001
            file_state["index_error"] = str(exc)

    return file_state["documents"], file_state["chunks"], file_state["reports"], file_state["index_error"]


def _sync_conversation_title_editor(conversations: list[dict]) -> dict | None:
    """Retorna a conversa ativa para alimentar o editor de nome sem alterar o estado do widget já instanciado."""
    active_id = st.session_state.active_conversation_id
    active_conversation = next((item for item in conversations if item["id"] == active_id), None)

    if active_conversation is None:
        st.session_state.conversation_title_editor_conversation_id = None
        return None

    if st.session_state.conversation_title_editor_conversation_id != active_id:
        st.session_state.conversation_title_editor_conversation_id = active_id
        st.session_state.conversation_title_editor_nonce += 1

    return active_conversation


def render_sidebar() -> dict:
    """Renderiza a sidebar completa e retorna a configuração operacional atual."""
    with st.sidebar:
        st.markdown(
            """
            <div class="brand-card">
                <div class="brand-title">DostoLab AI Chat</div>
                <div class="brand-subtitle">Chat técnico com OpenAI, streaming, busca semântica, SQLite e exportação avançada.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        render_sidebar_section_title("OpenAI")
        env_api_key = get_env_api_key()
        api_source = st.radio(
            "Origem da API Key",
            options=["Digitar na interface", "Usar variável de ambiente (.env)"],
            index=1 if env_api_key else 0,
            help="Na interface a chave é temporária nesta sessão. No .env ela fica persistente no projeto.",
        )
        if api_source == "Digitar na interface":
            st.text_input(
                "API Key",
                key="manual_api_key",
                type="password",
                placeholder="Cole sua API Key",
            )
            api_key = st.session_state.manual_api_key.strip()
        else:
            api_key = env_api_key
            st.caption("Usando OPENAI_API_KEY do .env, se disponível.")

        st.selectbox(
            "Modelo de chat",
            options=DEFAULT_CHAT_MODELS + ["Outro (digitar manualmente)"],
            key="selected_model",
            help="Troque rapidamente entre modelos ou informe qualquer outro manualmente.",
        )
        if st.session_state.selected_model == "Outro (digitar manualmente)":
            st.text_input(
                "Modelo personalizado",
                key="custom_model",
                placeholder="Ex.: gpt-4.1",
            )

        selected_model = get_selected_model()
        st.selectbox(
            "Perfil de prompt",
            options=PROMPT_PROFILE_OPTIONS,
            key="prompt_profile",
            help="Perfis prontos para programação, ESPHome, documentação, code review e também conversas gerais.",
        )

        with st.expander("Preferências", expanded=False):
            st.toggle("Streaming de resposta", key="streaming_enabled")
            st.toggle("Busca semântica com embeddings", key="semantic_search_enabled")
            st.toggle("Resumo automático do histórico", key="auto_summary_enabled")
            st.toggle("Mostrar painéis técnicos", key="show_debug_panels")
            st.slider("Mensagens recentes mantidas no contexto", 4, 16, key="recent_messages_window")
            st.slider("Iniciar resumo automático após", 8, 30, key="summary_trigger_messages")
            st.slider("Chunks recuperados por busca semântica", 1, 8, key="retrieval_top_k")
            st.text_input("Modelo de embeddings", key="embedding_model")

        render_sidebar_section_title("Arquivos e contexto")
        uploaded_files = st.file_uploader(
            "Envie arquivos",
            type=["md", "txt", "pdf", "py", "c", "cpp", "json", "yaml", "yml", "csv", "docx"],
            accept_multiple_files=True,
            help="Os arquivos são lidos e usados como contexto. Se embeddings estiverem ativos, a recuperação é semântica por chunks.",
        )
        documents, chunks, reports, index_error = _sync_file_state(api_key, uploaded_files)

        if reports:
            st.markdown('<div class="soft-panel">', unsafe_allow_html=True)
            st.markdown("**Arquivos processados**")
            for report in reports:
                mode = "indexado" if report["chunk_count"] else "lido"
                status = "truncado" if report["truncated"] else "completo"
                st.markdown(
                    f"- `{report['name']}` · {report['chars']} chars · {report['chunk_count']} chunks · {mode} · {status}"
                )
            st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.caption("Nenhum arquivo carregado nesta sessão.")

        if index_error:
            st.warning(f"Embeddings indisponíveis no momento: {index_error}")

        render_sidebar_section_title("Conversas")
        col_new, col_refresh = st.columns(2)
        with col_new:
            if st.button("Nova conversa", width="stretch"):
                st.session_state.active_conversation_id = create_conversation("Nova conversa")
                st.rerun()
        with col_refresh:
            if st.button("Atualizar", width="stretch"):
                st.rerun()

        conversations = list_conversations()
        if conversations:
            labels = [item["label"] for item in conversations]
            mapping = {item["label"]: item["id"] for item in conversations}
            current = next((c["label"] for c in conversations if c["id"] == st.session_state.active_conversation_id), None)
            if current is None:
                current = labels[0]
                st.session_state.active_conversation_id = mapping[current]
            selected_label = st.selectbox("Conversa ativa", options=labels, index=labels.index(current))
            st.session_state.active_conversation_id = mapping[selected_label]
            active_conversation = _sync_conversation_title_editor(conversations)

            with st.expander("Gerenciar conversa ativa", expanded=False):
                title_input_key = (
                    f"conversation_title_editor_"
                    f"{st.session_state.active_conversation_id}_"
                    f"{st.session_state.conversation_title_editor_nonce}"
                )
                title_default_value = active_conversation["title"] if active_conversation else ""
                new_title = st.text_input(
                    "Novo nome da conversa",
                    key=title_input_key,
                    value=title_default_value,
                    placeholder="Digite um nome curto e claro",
                )
                col_rename, col_delete = st.columns(2)
                with col_rename:
                    if st.button("Renomear", width="stretch"):
                        clean_title = new_title.strip()
                        if not clean_title:
                            st.error("Digite um nome válido para a conversa.")
                        else:
                            update_conversation_title(st.session_state.active_conversation_id, clean_title)
                            st.session_state.conversation_title_editor_nonce += 1
                            st.success("Conversa renomeada.")
                            st.rerun()

                delete_confirm_key = (
                    f"confirm_delete_conversation_"
                    f"{st.session_state.active_conversation_id}_"
                    f"{st.session_state.confirm_delete_conversation_nonce}"
                )
                delete_confirm_checked = st.checkbox(
                    "Confirmar exclusão desta conversa",
                    key=delete_confirm_key,
                )
                with col_delete:
                    if st.button("Apagar esta conversa", width="stretch", type="secondary"):
                        if delete_confirm_checked:
                            current_id = st.session_state.active_conversation_id
                            fallback_id = next((item["id"] for item in conversations if item["id"] != current_id), None)
                            delete_conversation(current_id)
                            st.session_state.active_conversation_id = fallback_id
                            st.session_state.search_results = [
                                item for item in st.session_state.search_results if item["conversation_id"] != current_id
                            ]
                            st.session_state.conversation_title_editor_conversation_id = None
                            st.session_state.conversation_title_editor_nonce += 1
                            st.session_state.confirm_delete_conversation_nonce += 1
                            st.success("Conversa apagada com sucesso.")
                            st.rerun()
                        else:
                            st.error("Marque a confirmação antes de apagar a conversa.")
        else:
            st.caption("Ainda não há conversas salvas.")

        render_sidebar_section_title("Busca no histórico SQLite")
        st.text_input("Termo", key="search_term", placeholder="Ex.: streamlit, sqlite, esp32")
        model_options = ["Todos"] + [item for item in DEFAULT_CHAT_MODELS if item]
        st.selectbox("Modelo", options=model_options, key="search_model")
        col_d1, col_d2 = st.columns(2)
        with col_d1:
            st.date_input("De", key="search_date_from", value=None, format="DD/MM/YYYY")
        with col_d2:
            st.date_input("Até", key="search_date_to", value=None, format="DD/MM/YYYY")
        if st.button("Pesquisar histórico", width="stretch"):
            st.session_state.search_results = search_history(
                term=st.session_state.search_term.strip(),
                model=None if st.session_state.search_model == "Todos" else st.session_state.search_model,
                date_from=st.session_state.search_date_from,
                date_to=st.session_state.search_date_to,
            )
        if st.session_state.search_results:
            st.markdown('<div class="soft-panel">', unsafe_allow_html=True)
            st.markdown("**Resultados**")
            for item in st.session_state.search_results[:12]:
                st.markdown(f"**{item['title']}**")
                st.caption(f"{item['created_at']} · {item['role']} · {item['model'] or 'sem modelo'}")
                st.markdown(item["snippet"])
                if st.button(f"Abrir conversa #{item['conversation_id']}", key=f"open-search-{item['message_id']}"):
                    st.session_state.active_conversation_id = item["conversation_id"]
                    st.rerun()
                st.markdown("---")
            st.markdown("</div>", unsafe_allow_html=True)

        render_sidebar_section_title("Exportação")
        export_scope = st.selectbox("Escopo", options=EXPORT_SCOPE_OPTIONS)
        export_format = st.selectbox("Formato", options=EXPORT_FORMATS)
        current_conv = st.session_state.active_conversation_id
        export_bytes = build_export_bytes(
            export_format=export_format,
            scope=export_scope,
            conversation_id=current_conv,
        )
        export_filename = get_export_filename(export_scope, export_format, current_conv)
        st.download_button(
            label="Baixar exportação",
            data=export_bytes,
            file_name=export_filename,
            mime="application/octet-stream",
            width="stretch",
        )

        render_sidebar_section_title("SQLite")
        confirm_reset_key = f"confirm_reset_{st.session_state.confirm_reset_nonce}"
        confirm_reset_checked = st.checkbox(
            "Confirmar limpeza total do banco",
            key=confirm_reset_key,
        )
        if st.button("Apagar dados do SQLite", width="stretch", type="secondary"):
            if confirm_reset_checked:
                delete_all_data()
                st.session_state.active_conversation_id = None
                st.session_state.search_results = []
                st.session_state.confirm_reset_nonce += 1
                st.success("SQLite resetado com sucesso.")
                st.rerun()
            else:
                st.error("Marque a confirmação antes de apagar os dados.")

    return {
        "api_key": api_key,
        "model": selected_model,
        "profile": st.session_state.prompt_profile,
        "documents": documents,
        "chunks": chunks,
        "index": st.session_state.file_state.get("index", []),
    }


def render_chat(conversation_id: int | None) -> None:
    """Exibe as mensagens da conversa selecionada."""
    if conversation_id is None:
        render_empty_state()
        return

    messages = get_conversation_messages(conversation_id)
    if not messages:
        render_empty_state(
            title="Sua nova conversa está pronta.",
            description="Envie uma mensagem para começar. Tudo será salvo no SQLite e poderá ser exportado depois.",
        )
        return

    for message in messages:
        with st.chat_message("user" if message["role"] == "user" else "assistant"):
            st.markdown(message["content"])


def _render_runtime_panels(retrieval: RetrievalResult, summary_state: dict | None) -> None:
    """Renderiza painéis de apoio quando o modo técnico estiver habilitado."""
    if not st.session_state.show_debug_panels:
        return

    with st.expander("Painel técnico — contexto recuperado", expanded=False):
        if summary_state and summary_state.get("summary_text"):
            st.markdown("**Resumo automático atual**")
            st.markdown(summary_state["summary_text"])
            st.markdown("---")
        if retrieval.hits:
            st.markdown("**Chunks recuperados por embeddings**")
            for hit in retrieval.hits:
                st.markdown(
                    f"- `{hit['source_name']}` · chunk {hit['chunk_index']} · score {hit['score']:.3f}"
                )
        else:
            st.caption("Nenhum chunk recuperado nesta interação.")


def handle_user_prompt(runtime: dict) -> None:
    """Processa a mensagem do usuário, gera a resposta e salva tudo no banco."""
    prompt = st.chat_input("Escreva sua mensagem técnica aqui…")
    if not prompt:
        return

    api_key = runtime["api_key"].strip()
    model = runtime["model"].strip()
    profile = runtime["profile"]

    if not api_key:
        st.error("Informe uma API Key válida antes de conversar.")
        return

    conversation_id = st.session_state.active_conversation_id
    if conversation_id is None:
        conversation_id = create_conversation(create_conversation_title(prompt))
        st.session_state.active_conversation_id = conversation_id

    previous_messages = get_conversation_messages(conversation_id)
    save_message(conversation_id, "user", prompt, model=model)
    if not previous_messages:
        update_conversation_title(conversation_id, create_conversation_title(prompt))

    full_messages = get_conversation_messages(conversation_id)

    summary_state = None
    if st.session_state.auto_summary_enabled:
        try:
            summary_state = maybe_refresh_summary(
                api_key=api_key,
                model=model,
                conversation_id=conversation_id,
                recent_window=st.session_state.recent_messages_window,
                trigger_count=st.session_state.summary_trigger_messages,
            )
        except Exception as exc:  # noqa: BLE001
            summary_state = {"summary_text": "", "error": str(exc)}

    retrieval = RetrievalResult(hits=[])
    if st.session_state.semantic_search_enabled and runtime["index"]:
        retrieval = retrieve_relevant_chunks(
            api_key=api_key,
            embedding_model=st.session_state.embedding_model,
            query=prompt,
            index=runtime["index"],
            top_k=st.session_state.retrieval_top_k,
        )

    system_prompt = build_system_prompt(profile)
    model_input = build_model_input(
        messages=full_messages,
        summary_text=(summary_state or {}).get("summary_text", ""),
        summary_until_message_id=(summary_state or {}).get("last_message_id"),
        retrieved_chunks=retrieval.hits,
        recent_window=st.session_state.recent_messages_window,
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        final_text = ""
        try:
            if st.session_state.streaming_enabled:
                collected: list[str] = []
                for delta in stream_response_text(
                    api_key=api_key,
                    model=model,
                    system_prompt=system_prompt,
                    input_text=model_input,
                ):
                    collected.append(delta)
                    placeholder.markdown("".join(collected) + "▌")
                final_text = "".join(collected).strip()
                if not final_text:
                    final_text = generate_response_text(
                        api_key=api_key,
                        model=model,
                        system_prompt=system_prompt,
                        input_text=model_input,
                    )
            else:
                final_text = generate_response_text(
                    api_key=api_key,
                    model=model,
                    system_prompt=system_prompt,
                    input_text=model_input,
                )
        except OpenAIServiceError as exc:
            placeholder.error(str(exc))
            return
        except Exception as exc:  # noqa: BLE001
            placeholder.error(f"Erro inesperado: {exc}")
            return

        placeholder.markdown(final_text)
        save_message(conversation_id, "assistant", final_text, model=model)
        _render_runtime_panels(retrieval, summary_state)

    st.rerun()


def main() -> None:
    """Ponto de entrada da aplicação."""
    init_db()
    ensure_state()
    inject_custom_css()
    render_header(APP_NAME, APP_SUBTITLE)

    runtime = render_sidebar()
    stats = get_database_stats()
    render_status_banner(
        api_key_loaded=bool(runtime["api_key"].strip()),
        docs_loaded=len(runtime["documents"]),
        embeddings_ready=bool(st.session_state.file_state.get("index")),
    )
    render_badges_bar(
        model_label=runtime["model"],
        profile_label=runtime["profile"],
        embeddings_enabled=st.session_state.semantic_search_enabled,
        streaming_enabled=st.session_state.streaming_enabled,
        auto_summary_enabled=st.session_state.auto_summary_enabled,
    )
    render_metric_cards(
        total_conversations=stats["total_conversations"],
        total_messages=stats["total_messages"],
        db_size_mb=stats["db_size_mb"],
        indexed_chunks=len(st.session_state.file_state.get("index", [])),
    )

    render_chat(st.session_state.active_conversation_id)
    handle_user_prompt(runtime)


if __name__ == "__main__":
    main()
