"""
export.py
Write analysis results to a JSON or Markdown report (standard library only).
"""

import json
from pathlib import Path
from typing import Any, Dict, List


def _cell(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def _table(headers: List[str], rows: List[List[object]]) -> List[str]:
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    lines += ["| " + " | ".join(_cell(c) for c in row) + " |" for row in rows]
    return lines


def to_markdown(report: Dict[str, Any]) -> str:
    lines = [f"# DejaVault report ({report.get('mode', 'unknown')})", ""]
    if report.get("clue"):
        lines += [f"Clue: `{report['clue']}`", ""]
    if report.get("locked_notes"):
        lines += ["## Locked notes", ""]
        lines += _table(
            ["ID", "Title", "Hint", "Date"],
            [[n["pk"], n["title"], n["hint"] or "", n["date"]] for n in report["locked_notes"]],
        )
        lines.append("")
    if report.get("timeline"):
        lines += ["## Timeline", ""]
        lines += _table(
            ["ID", "Date", "Proximity", "Title"],
            [[n["pk"], n["date"], n["proximity"], n["title"]] for n in report["timeline"]],
        )
        lines.append("")
    if report.get("hint_columns"):
        lines += ["## Hint columns", ""]
        lines += _table(
            ["Table", "Column", "Value"],
            [[h["table"], h["column"], h["value"]] for h in report["hint_columns"]],
        )
        lines.append("")
    if report.get("clue_matches"):
        lines += ["## Clue matches", ""]
        matches = report["clue_matches"]
        if "table" in matches[0]:
            lines += _table(
                ["Table", "Column", "Snippet"], [[m["table"], m["column"], m["snippet"]] for m in matches]
            )
        else:
            lines += _table(["ID", "Date", "Title"], [[m["pk"], m["date"], m["title"]] for m in matches])
        lines.append("")
    lines += ["## Memory joggers", ""]
    lines.append("- Names: " + (", ".join(report.get("names", [])) or "none"))
    lines.append("- Numbers: " + (", ".join(report.get("numbers", [])) or "none"))
    return "\n".join(lines) + "\n"


def export_report(report: Dict[str, Any], path: str) -> None:
    """Write ``report`` to ``path``; the format comes from the extension (.json or .md)."""
    target = Path(path)
    suffix = target.suffix.lower()
    if suffix == ".json":
        text = json.dumps(report, indent=2, ensure_ascii=False, default=str) + "\n"
    elif suffix == ".md":
        text = to_markdown(report)
    else:
        raise ValueError("--export path must end in .json or .md")
    target.write_text(text, encoding="utf-8")
