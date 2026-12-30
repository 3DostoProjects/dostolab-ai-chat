# DostoLab AI Chat: histórico em SQLite
# Dostoiewsky Carvalho | DostoLab Tecnologia LTDA | https://dostolab.com.br
# Licença: veja o arquivo LICENSE

from __future__ import annotations

import sqlite3
from datetime import date, datetime
from pathlib import Path
from typing import Any

from src.config import DB_PATH


def _ensure_database_directory() -> None:
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)


def get_connection() -> sqlite3.Connection:
    _ensure_database_directory()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _now() -> str:
    return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                model TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (conversation_id) REFERENCES conversations (id) ON DELETE CASCADE
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS conversation_summaries (
                conversation_id INTEGER PRIMARY KEY,
                summary_text TEXT NOT NULL,
                last_message_id INTEGER NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (conversation_id) REFERENCES conversations (id) ON DELETE CASCADE
            )
            """
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_messages_conversation_id ON messages (conversation_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_messages_created_at ON messages (created_at)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_messages_model ON messages (model)")
        conn.commit()


def create_conversation(title: str = "Nova conversa") -> int:
    ts = _now()
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO conversations (title, created_at, updated_at) VALUES (?, ?, ?)",
            (title, ts, ts),
        )
        conn.commit()
        return int(cur.lastrowid)


def update_conversation_title(conversation_id: int, new_title: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE conversations SET title = ?, updated_at = ? WHERE id = ?",
            (new_title, _now(), conversation_id),
        )
        conn.commit()


def list_conversations() -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, title, created_at, updated_at FROM conversations ORDER BY updated_at DESC, id DESC"
        ).fetchall()
    return [
        {
            "id": row["id"],
            "title": row["title"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
            "label": f"{row['title']} · {row['updated_at']}",
        }
        for row in rows
    ]


def save_message(conversation_id: int, role: str, content: str, model: str | None = None) -> int:
    ts = _now()
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO messages (conversation_id, role, content, model, created_at) VALUES (?, ?, ?, ?, ?)",
            (conversation_id, role, content, model, ts),
        )
        conn.execute(
            "UPDATE conversations SET updated_at = ? WHERE id = ?",
            (ts, conversation_id),
        )
        conn.commit()
        return int(cur.lastrowid)


def get_conversation_messages(conversation_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, role, content, model, created_at FROM messages WHERE conversation_id = ? ORDER BY id ASC",
            (conversation_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def get_conversation_summary(conversation_id: int) -> dict[str, Any] | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT conversation_id, summary_text, last_message_id, updated_at FROM conversation_summaries WHERE conversation_id = ?",
            (conversation_id,),
        ).fetchone()
    return dict(row) if row else None


def upsert_conversation_summary(conversation_id: int, summary_text: str, last_message_id: int) -> None:
    ts = _now()
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO conversation_summaries (conversation_id, summary_text, last_message_id, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(conversation_id)
            DO UPDATE SET summary_text = excluded.summary_text,
                          last_message_id = excluded.last_message_id,
                          updated_at = excluded.updated_at
            """,
            (conversation_id, summary_text, last_message_id, ts),
        )
        conn.commit()




def delete_conversation(conversation_id: int) -> None:
    """Apaga uma conversa específica e tudo o que estiver ligado a ela."""
    with get_connection() as conn:
        conn.execute("DELETE FROM conversations WHERE id = ?", (conversation_id,))
        conn.commit()

def delete_all_data() -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM conversation_summaries")
        conn.execute("DELETE FROM messages")
        conn.execute("DELETE FROM conversations")
        conn.commit()


def get_database_stats() -> dict[str, Any]:
    with get_connection() as conn:
        total_conversations = conn.execute("SELECT COUNT(*) FROM conversations").fetchone()[0]
        total_messages = conn.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
    db_size_mb = round(DB_PATH.stat().st_size / (1024 * 1024), 3) if DB_PATH.exists() else 0.0
    return {
        "total_conversations": total_conversations,
        "total_messages": total_messages,
        "db_size_mb": db_size_mb,
    }


def search_history(
    term: str = "",
    model: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    limit: int = 100,
) -> list[dict[str, Any]]:
    conditions = []
    params: list[Any] = []

    if term:
        conditions.append("LOWER(messages.content) LIKE ?")
        params.append(f"%{term.lower()}%")
    if model:
        conditions.append("messages.model = ?")
        params.append(model)
    if date_from:
        conditions.append("date(messages.created_at) >= date(?)")
        params.append(date_from.isoformat())
    if date_to:
        conditions.append("date(messages.created_at) <= date(?)")
        params.append(date_to.isoformat())

    where_clause = "WHERE " + " AND ".join(conditions) if conditions else ""
    sql = f"""
        SELECT
            messages.id AS message_id,
            messages.conversation_id,
            conversations.title,
            messages.role,
            messages.model,
            messages.created_at,
            messages.content
        FROM messages
        JOIN conversations ON conversations.id = messages.conversation_id
        {where_clause}
        ORDER BY messages.created_at DESC, messages.id DESC
        LIMIT ?
    """
    params.append(limit)

    with get_connection() as conn:
        rows = conn.execute(sql, params).fetchall()

    results = []
    for row in rows:
        content = row["content"].strip().replace("\n", " ")
        snippet = content[:240] + ("..." if len(content) > 240 else "")
        results.append(
            {
                "message_id": row["message_id"],
                "conversation_id": row["conversation_id"],
                "title": row["title"],
                "role": row["role"],
                "model": row["model"],
                "created_at": row["created_at"],
                "snippet": snippet,
            }
        )
    return results


def export_dataset(scope: str, conversation_id: int | None = None) -> list[dict[str, Any]]:
    with get_connection() as conn:
        if scope == "Conversa atual" and conversation_id is not None:
            conv_rows = conn.execute(
                "SELECT id, title, created_at, updated_at FROM conversations WHERE id = ?",
                (conversation_id,),
            ).fetchall()
        else:
            conv_rows = conn.execute(
                "SELECT id, title, created_at, updated_at FROM conversations ORDER BY created_at ASC, id ASC"
            ).fetchall()

    dataset: list[dict[str, Any]] = []
    for conv in conv_rows:
        summary = get_conversation_summary(conv["id"])
        dataset.append(
            {
                "id": conv["id"],
                "title": conv["title"],
                "created_at": conv["created_at"],
                "updated_at": conv["updated_at"],
                "summary": summary,
                "messages": get_conversation_messages(conv["id"]),
            }
        )
    return dataset
