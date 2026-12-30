# DostoLab AI Chat: exportação
# Dostoiewsky Carvalho | DostoLab Tecnologia LTDA | https://dostolab.com.br
# Licença: veja o arquivo LICENSE

from __future__ import annotations

import io
import json
from textwrap import wrap

import yaml
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from src.database import export_dataset


def _dataset_to_txt(dataset: list[dict]) -> str:
    if not dataset:
        return "DostoLab AI Chat\n\nNenhuma conversa disponível.\n"
    lines = ["DostoLab AI Chat", "=" * 80, ""]
    for conv in dataset:
        lines.append(f"Conversa #{conv['id']}: {conv['title']}")
        lines.append(f"Criada em: {conv['created_at']}")
        lines.append(f"Atualizada em: {conv['updated_at']}")
        if conv.get("summary"):
            lines.append("Resumo automático:")
            lines.append(conv["summary"]["summary_text"])
        lines.append("-" * 80)
        for msg in conv["messages"]:
            lines.append(f"[{msg['created_at']}] {msg['role'].upper()} | modelo={msg['model'] or '-'}")
            lines.append(msg["content"])
            lines.append("")
        lines.append("=" * 80)
        lines.append("")
    return "\n".join(lines)


def _dataset_to_md(dataset: list[dict]) -> str:
    if not dataset:
        return "# DostoLab AI Chat\n\nNenhuma conversa disponível.\n"
    blocks = ["# DostoLab AI Chat", ""]
    for conv in dataset:
        blocks.extend(
            [
                f"## Conversa #{conv['id']} — {conv['title']}",
                f"- Criada em: {conv['created_at']}",
                f"- Atualizada em: {conv['updated_at']}",
            ]
        )
        if conv.get("summary"):
            blocks.extend(["", "### Resumo automático", conv["summary"]["summary_text"]])
        blocks.append("")
        for msg in conv["messages"]:
            blocks.extend(
                [
                    f"### {msg['role'].capitalize()} · {msg['created_at']}",
                    f"**Modelo:** `{msg['model'] or '-'}`",
                    "",
                    msg["content"],
                    "",
                ]
            )
    return "\n".join(blocks)


def _dataset_to_json_bytes(dataset: list[dict]) -> bytes:
    return json.dumps(dataset, indent=2, ensure_ascii=False).encode("utf-8")


def _dataset_to_yaml_bytes(dataset: list[dict]) -> bytes:
    return yaml.safe_dump(dataset, allow_unicode=True, sort_keys=False).encode("utf-8")


def _text_to_pdf_bytes(text: str) -> bytes:
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    y = height - 40
    for line in text.splitlines():
        wrapped = wrap(line, width=110) or [""]
        for subline in wrapped:
            if y < 40:
                pdf.showPage()
                y = height - 40
            pdf.drawString(40, y, subline)
            y -= 14
    pdf.save()
    buffer.seek(0)
    return buffer.read()


def build_export_bytes(export_format: str, scope: str, conversation_id: int | None = None) -> bytes:
    dataset = export_dataset(scope=scope, conversation_id=conversation_id)
    if export_format == "txt":
        return _dataset_to_txt(dataset).encode("utf-8")
    if export_format == "md":
        return _dataset_to_md(dataset).encode("utf-8")
    if export_format == "json":
        return _dataset_to_json_bytes(dataset)
    if export_format == "yaml":
        return _dataset_to_yaml_bytes(dataset)
    if export_format == "pdf":
        return _text_to_pdf_bytes(_dataset_to_txt(dataset))
    raise ValueError(f"Formato não suportado: {export_format}")


def get_export_filename(scope: str, export_format: str, conversation_id: int | None) -> str:
    prefix = "conversa_atual" if scope == "Conversa atual" else "historico_completo"
    suffix = f"_{conversation_id}" if scope == "Conversa atual" and conversation_id is not None else ""
    return f"dostolab_ai_chat_{prefix}{suffix}.{export_format}"
