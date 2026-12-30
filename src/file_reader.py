# DostoLab AI Chat: leitura de arquivos
# Dostoiewsky Carvalho | DostoLab Tecnologia LTDA | https://dostolab.com.br
# Licença: veja o arquivo LICENSE

from __future__ import annotations

import csv
import io
import json
from hashlib import sha256
from typing import Iterable

import yaml
from docx import Document
from pypdf import PdfReader

SUPPORTED_EXTENSIONS = {
    "md",
    "txt",
    "pdf",
    "py",
    "c",
    "cpp",
    "json",
    "yaml",
    "yml",
    "csv",
    "docx",
}
MAX_CHARS_PER_FILE = 40000
CHUNK_SIZE = 1400
CHUNK_OVERLAP = 180


def _truncate(text: str, limit: int) -> tuple[str, bool]:
    cleaned = text.strip()
    if len(cleaned) <= limit:
        return cleaned, False
    return cleaned[:limit].rstrip() + "\n\n[conteúdo truncado]", True


def _read_text(raw_bytes: bytes) -> str:
    return raw_bytes.decode("utf-8", errors="ignore")


def _read_pdf(raw_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(raw_bytes))
    return "\n\n".join(page.extract_text() or "" for page in reader.pages).strip()


def _read_json(raw_bytes: bytes) -> str:
    data = json.loads(raw_bytes.decode("utf-8", errors="ignore"))
    return json.dumps(data, indent=2, ensure_ascii=False)


def _read_yaml(raw_bytes: bytes) -> str:
    data = yaml.safe_load(raw_bytes.decode("utf-8", errors="ignore"))
    return yaml.safe_dump(data, allow_unicode=True, sort_keys=False)


def _read_csv(raw_bytes: bytes) -> str:
    reader = csv.reader(io.StringIO(raw_bytes.decode("utf-8", errors="ignore")))
    rows = list(reader)
    if not rows:
        return ""
    return "\n".join(", ".join(cell for cell in row) for row in rows)


def _read_docx(raw_bytes: bytes) -> str:
    doc = Document(io.BytesIO(raw_bytes))
    parts = [p.text for p in doc.paragraphs if p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text.strip() for cell in row.cells))
    return "\n".join(parts).strip()


def read_file_by_extension(file_name: str, raw_bytes: bytes) -> str:
    ext = file_name.lower().rsplit(".", 1)[-1]
    if ext not in SUPPORTED_EXTENSIONS:
        return ""
    if ext in {"md", "txt", "py", "c", "cpp"}:
        return _read_text(raw_bytes)
    if ext == "pdf":
        return _read_pdf(raw_bytes)
    if ext == "json":
        return _read_json(raw_bytes)
    if ext in {"yaml", "yml"}:
        return _read_yaml(raw_bytes)
    if ext == "csv":
        return _read_csv(raw_bytes)
    if ext == "docx":
        return _read_docx(raw_bytes)
    return ""


def chunk_text(text: str, source_name: str) -> list[dict]:
    """Quebra textos longos em chunks com pequena sobreposição."""
    cleaned = text.strip()
    if not cleaned:
        return []

    chunks: list[dict] = []
    start = 0
    idx = 0
    while start < len(cleaned):
        end = min(len(cleaned), start + CHUNK_SIZE)
        chunk = cleaned[start:end].strip()
        if chunk:
            chunks.append(
                {
                    "source_name": source_name,
                    "chunk_index": idx,
                    "text": chunk,
                }
            )
            idx += 1
        if end >= len(cleaned):
            break
        start = max(0, end - CHUNK_OVERLAP)
    return chunks


def process_uploaded_files(uploaded_files: Iterable | None) -> tuple[list[dict], list[dict], list[dict], str | None]:
    if not uploaded_files:
        return [], [], [], None

    documents: list[dict] = []
    chunks: list[dict] = []
    reports: list[dict] = []
    signature_parts: list[str] = []

    for uploaded in uploaded_files:
        raw_bytes = uploaded.getvalue()
        signature_parts.append(f"{uploaded.name}:{sha256(raw_bytes).hexdigest()}")
        content = read_file_by_extension(uploaded.name, raw_bytes)
        content, truncated = _truncate(content, MAX_CHARS_PER_FILE)
        if not content:
            continue

        file_chunks = chunk_text(content, uploaded.name)
        documents.append({"name": uploaded.name, "content": content})
        chunks.extend(file_chunks)
        reports.append(
            {
                "name": uploaded.name,
                "chars": len(content),
                "truncated": truncated,
                "chunk_count": len(file_chunks),
            }
        )

    signature = sha256("|".join(signature_parts).encode("utf-8")).hexdigest() if signature_parts else None
    return documents, chunks, reports, signature
