#!/usr/bin/env python3
"""Порог качества полигона АСС: целость внутренних ссылок, обязательные теги, кодировка.

Возврат 0 — CI зелёный; 1 — красный (авто-мерж заблокирован, политике §17 п. 8 ТЗ АСС).
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAILURES: list[str] = []


def html_pages() -> list[Path]:
    pages = sorted(p for p in ROOT.rglob("*.html") if p.is_file())
    if not pages:
        FAILURES.append("не найдено ни одной HTML-страницы")
    return pages


def check_page(page: Path) -> None:
    rel = page.relative_to(ROOT).as_posix()
    try:
        text = page.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        FAILURES.append(f"{rel}: файл не в UTF-8 ({exc})")
        return
    if "<title>" not in text:
        FAILURES.append(f"{rel}: нет <title>")
    if 'charset="utf-8"' not in text and "charset=utf-8" not in text:
        FAILURES.append(f'{rel}: нет <meta charset="utf-8">')
    for match in re.finditer(r'(?:href|src)="([^"#?]+)"', text):
        target = match.group(1)
        if target.startswith(("http://", "https://", "mailto:", "/")):
            continue
        resolved = (page.parent / target).resolve()
        if not resolved.exists():
            FAILURES.append(f"{rel}: битая ссылка -> {target}")


def main() -> int:
    pages = html_pages()
    for page in pages:
        check_page(page)
    if FAILURES:
        print("CI ПРОВАЛЕН:")
        for item in FAILURES:
            print(f"  - {item}")
        return 1
    print(f"CI OK: страниц {len(pages)}, ссылки целы, разметка и кодировка в порядке")
    return 0


if __name__ == "__main__":
    sys.exit(main())
