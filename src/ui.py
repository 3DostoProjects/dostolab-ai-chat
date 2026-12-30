# DostoLab AI Chat: aparência
# Dostoiewsky Carvalho | DostoLab Tecnologia LTDA | https://dostolab.com.br
# Licença: veja o arquivo LICENSE

from __future__ import annotations

import streamlit as st


def inject_custom_css() -> None:
    st.markdown(
        """
        <style>
            :root {
                --dl-bg: #000000;
                --dl-surface: #0a0a0a;
                --dl-surface-2: #121212;
                --dl-accent: #C9F31D;
                --dl-text: #FFFFFF;
                --dl-muted: #BDBDBD;
                --dl-border: rgba(201, 243, 29, 0.22);
                --dl-green: #8BEA4E;
                --dl-red: #FF6B6B;
                --dl-blue: #67B7FF;
            }
            .stApp { background: var(--dl-bg); color: var(--dl-text); }
            [data-testid="stHeader"] { background: rgba(0,0,0,0); }
            [data-testid="stSidebar"] {
                background: linear-gradient(180deg, #050505 0%, #0a0a0a 100%);
                border-right: 1px solid var(--dl-border);
            }
            .app-topbar {
                position: sticky;
                top: 0;
                z-index: 999;
                margin-bottom: 1rem;
                background: linear-gradient(180deg, rgba(0,0,0,0.96) 0%, rgba(0,0,0,0.90) 72%, rgba(0,0,0,0.10) 100%);
                backdrop-filter: blur(8px);
                padding: 0.15rem 0 0.8rem 0;
            }
            .app-topbar-inner {
                border-bottom: 1px solid rgba(201,243,29,0.14);
                padding-bottom: 0.65rem;
            }
            .main-title {
                font-size: 2.85rem; font-weight: 900; color: var(--dl-accent);
                margin-bottom: 0.2rem; letter-spacing: 0.35px; line-height: 1.05;
            }
            .main-subtitle {
                color: var(--dl-text); opacity: 0.88; margin-bottom: 0;
                font-size: 1rem;
            }
            .brand-card, .soft-panel, .empty-state, .status-banner {
                background: linear-gradient(180deg, rgba(201,243,29,0.06), rgba(255,255,255,0.02));
                border: 1px solid var(--dl-border);
                border-radius: 18px; padding: 1rem;
            }
            .brand-title { font-size: 1.18rem; font-weight: 800; color: var(--dl-accent); }
            .brand-subtitle { color: var(--dl-text); opacity: 0.85; font-size: 0.92rem; margin-top: 0.35rem; }
            .section-title {
                color: var(--dl-accent); font-weight: 700; font-size: 0.98rem;
                margin-top: 1rem; margin-bottom: 0.4rem;
            }
            .badge-row { display:flex; flex-wrap:wrap; gap:0.5rem; margin: 0.2rem 0 1rem 0; }
            .badge-chip {
                padding: 0.38rem 0.7rem; border-radius: 999px; font-size: 0.85rem;
                border: 1px solid rgba(255,255,255,0.09); background: #101010; color: var(--dl-text);
                transition: transform 0.15s ease, box-shadow 0.15s ease;
            }
            .badge-chip:hover { transform: translateY(-1px); box-shadow: 0 6px 18px rgba(201,243,29,0.12); }
            .badge-chip.accent { border-color: var(--dl-border); color: var(--dl-accent); }
            .metric-grid { display:grid; grid-template-columns: repeat(4, 1fr); gap: 0.8rem; margin: 0.4rem 0 1.1rem 0; }
            .metric-card {
                background: var(--dl-surface);
                border: 1px solid rgba(255,255,255,0.08);
                border-radius: 16px; padding: 0.85rem 1rem;
                box-shadow: 0 12px 28px rgba(0,0,0,0.22);
                transition: transform 0.15s ease, border-color 0.15s ease;
            }
            .metric-card:hover { transform: translateY(-2px); border-color: var(--dl-border); }
            .metric-label { font-size: 0.82rem; color: var(--dl-muted); }
            .metric-value { font-size: 1.2rem; font-weight: 800; color: var(--dl-text); margin-top: 0.15rem; }
            .status-dot { width: 10px; height: 10px; border-radius: 50%; display:inline-block; margin-right: 0.45rem; }
            .ok { background: var(--dl-green); }
            .warn { background: var(--dl-red); }
            [data-testid="stChatMessage"] {
                background: var(--dl-surface);
                border: 1px solid rgba(255,255,255,0.08);
                border-radius: 18px;
                padding: 0.55rem 0.85rem;
                box-shadow: 0 10px 30px rgba(0,0,0,0.24);
            }
            .stButton > button, .stDownloadButton > button {
                background: var(--dl-accent);
                color: #000000;
                border: none;
                border-radius: 12px;
                font-weight: 800;
                transition: transform 0.15s ease, box-shadow 0.15s ease;
            }
            .stButton > button:hover, .stDownloadButton > button:hover {
                transform: translateY(-1px);
                box-shadow: 0 10px 24px rgba(201,243,29,0.22);
            }
            .stTextInput > div > div > input,
            .stTextArea textarea,
            .stSelectbox div[data-baseweb="select"] > div,
            .stDateInput input {
                background: var(--dl-surface-2);
                color: var(--dl-text);
                border-radius: 12px;
            }
            code, pre { border-radius: 12px !important; }
            h1,h2,h3,h4,h5,h6,p,span,label,div { color: var(--dl-text); }
            .stMarkdown a { color: var(--dl-accent); }
            @media (max-width: 980px) {
                .metric-grid { grid-template-columns: repeat(2, 1fr); }
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header(app_name: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="app-topbar">
            <div class="app-topbar-inner">
                <div class="main-title">{app_name}</div>
                <div class="main-subtitle">{subtitle}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_section_title(title: str) -> None:
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)


def render_status_banner(api_key_loaded: bool, docs_loaded: int, embeddings_ready: bool) -> None:
    st.markdown(
        f"""
        <div class="status-banner">
            <span class="status-dot {'ok' if api_key_loaded else 'warn'}"></span>API Key {'carregada' if api_key_loaded else 'não carregada'} &nbsp;&nbsp;•&nbsp;&nbsp;
            <span class="status-dot {'ok' if docs_loaded else 'warn'}"></span>{docs_loaded} arquivo(s) na sessão &nbsp;&nbsp;•&nbsp;&nbsp;
            <span class="status-dot {'ok' if embeddings_ready else 'warn'}"></span>Embeddings {'prontos' if embeddings_ready else 'indisponíveis'}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_badges_bar(
    model_label: str,
    profile_label: str,
    embeddings_enabled: bool,
    streaming_enabled: bool,
    auto_summary_enabled: bool,
) -> None:
    badges = [
        (f"Modelo: {model_label}", True),
        (f"Perfil: {profile_label}", True),
        ("Streaming", streaming_enabled),
        ("Embeddings", embeddings_enabled),
        ("Resumo automático", auto_summary_enabled),
    ]
    html = ['<div class="badge-row">']
    for label, active in badges:
        cls = "badge-chip accent" if active else "badge-chip"
        html.append(f'<div class="{cls}">{label}</div>')
    html.append("</div>")
    st.markdown("".join(html), unsafe_allow_html=True)


def render_metric_cards(total_conversations: int, total_messages: int, db_size_mb: float, indexed_chunks: int) -> None:
    st.markdown(
        f"""
        <div class="metric-grid">
            <div class="metric-card"><div class="metric-label">Conversas</div><div class="metric-value">{total_conversations}</div></div>
            <div class="metric-card"><div class="metric-label">Mensagens</div><div class="metric-value">{total_messages}</div></div>
            <div class="metric-card"><div class="metric-label">SQLite (MB)</div><div class="metric-value">{db_size_mb:.3f}</div></div>
            <div class="metric-card"><div class="metric-label">Chunks indexados</div><div class="metric-value">{indexed_chunks}</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty_state(
    title: str = "Comece uma nova conversa.",
    description: str = "Escolha o modelo, informe sua API Key, carregue arquivos se quiser e envie sua primeira mensagem.",
) -> None:
    st.markdown(
        f"""
        <div class="empty-state">
            <h3 style="margin-top: 0; color: #C9F31D;">{title}</h3>
            <p style="margin-bottom: 0;">{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
