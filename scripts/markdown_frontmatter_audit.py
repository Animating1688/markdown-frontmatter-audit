#!/usr/bin/env python3
"""Offline audit of YAML frontmatter in Markdown files.

This is a lightweight structural checker, not a full YAML parser. It catches
the common mistakes that break static-site generators and documentation tools.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path


KEY_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*)\s*:(.*)$")
LIST_ITEM_RE = re.compile(r"^\s*-\s+")


@dataclass
class Issue:
    file: str
    line: int
    code: str
    message: str


@dataclass
class Report:
    root: str
    files_scanned: int = 0
    files_with_frontmatter: int = 0
    issues: list[Issue] = field(default_factory=list)


def _strip_bom(text: str) -> str:
    return text[1:] if text.startswith("\ufeff") else text


def _split_frontmatter(text: str) -> tuple[list[str] | None, int, str | None]:
    """Return (frontmatter lines, 1-based closing line, error code)."""
    lines = text.splitlines()
    if not lines:
        return None, 0, "missing-frontmatter"
    if lines[0].strip() != "---":
        return None, 0, "missing-frontmatter"
    for index in range(1, len(lines)):
        if lines[index].strip() in {"---", "..."}:
            return lines[1:index], index + 1, None
    return lines[1:], 0, "unclosed-frontmatter"


def _unquoted_colon(value: str) -> bool:
    """Detect a bare colon inside a scalar that likely needs quoting."""
    value = value.strip()
    if not value or value.startswith(("|", ">", "[", "{", "-")):
        return False
    if value[0] in {"'", '"'}:
        return False
    return ": " in value or value.endswith(":")


def audit_file(path: Path, required: list[str]) -> Report:
    report = Report(root=str(path))
    report.files_scanned = 1
    text = _strip_bom(path.read_text(encoding="utf-8", errors="replace"))
    lines, closing_line, error = _split_frontmatter(text)
    if error == "missing-frontmatter":
        report.issues.append(
            Issue(str(path), 1, "missing-frontmatter", "文件没有以 --- 开头的 frontmatter")
        )
        return report
    if error == "unclosed-frontmatter":
        report.issues.append(
            Issue(str(path), 1, "unclosed-frontmatter", "frontmatter 没有结束的 --- 或 ...")
        )
        return report
    assert lines is not None
    report.files_with_frontmatter = 1
    seen: dict[str, int] = {}
    top_keys: set[str] = set()
    for offset, raw in enumerate(lines, start=2):
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if raw.startswith("\t"):
            report.issues.append(
                Issue(str(path), offset, "tab-indent", "YAML 缩进不能使用 Tab，请改用空格")
            )
            continue
        if line.startswith((" ", "-")):
            if LIST_ITEM_RE.match(line):
                continue
            # Indented continuation lines are allowed; only check top-level keys.
            continue
        match = KEY_RE.match(line)
        if not match:
            report.issues.append(
                Issue(str(path), offset, "malformed-line", "顶层行不是合法的 key: value")
            )
            continue
        key, value = match.group(1), match.group(2).strip()
        if key in seen:
            report.issues.append(
                Issue(
                    str(path),
                    offset,
                    "duplicate-key",
                    f"重复的顶层键 {key}（首次出现在第 {seen[key]} 行）",
                )
            )
        else:
            seen[key] = offset
            top_keys.add(key)
        if _unquoted_colon(value):
            report.issues.append(
                Issue(
                    str(path),
                    offset,
                    "unquoted-colon",
                    f"{key} 的值包含未加引号的冒号，建议用引号包起来",
                )
            )
        if value and value[0] in {"'", '"'} and value[-1:] != value[0]:
            report.issues.append(
                Issue(str(path), offset, "unclosed-quote", f"{key} 的引号没有闭合")
            )
    for key in required:
        if key not in top_keys:
            report.issues.append(
                Issue(str(path), 1, "missing-required-key", f"缺少必填 frontmatter 键 {key}")
            )
    return report


def audit(root: Path, required: list[str] | None = None) -> Report:
    required = required or []
    report = Report(root=str(root))
    files = [root] if root.is_file() else sorted(root.rglob("*.md"))
    for path in files:
        part = audit_file(path, required)
        report.files_scanned += part.files_scanned
        report.files_with_frontmatter += part.files_with_frontmatter
        report.issues.extend(part.issues)
    return report


def render_text(report: Report) -> str:
    lines = [
        f"Root: {report.root}",
        f"Markdown files: {report.files_scanned}",
        f"With frontmatter: {report.files_with_frontmatter}",
        f"Issues: {len(report.issues)}",
    ]
    for issue in report.issues:
        lines.append(f"- {issue.file}:{issue.line}: {issue.code}: {issue.message}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit Markdown YAML frontmatter offline.")
    parser.add_argument("root", type=Path)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--require", default="", help="逗号分隔的必填顶层键，例如 title,description")
    args = parser.parse_args()
    if not args.root.exists():
        print(f"Error: path not found: {args.root}", file=sys.stderr)
        return 2
    required = [item.strip() for item in args.require.split(",") if item.strip()]
    report = audit(args.root, required)
    if args.json:
        print(json.dumps(asdict(report), ensure_ascii=False, indent=2))
    else:
        print(render_text(report))
    return 0 if not report.issues else 1


if __name__ == "__main__":
    raise SystemExit(main())
