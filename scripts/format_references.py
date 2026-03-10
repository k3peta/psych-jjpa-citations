#!/usr/bin/env python3
"""Format unordered CSV references into a 心理学研究-style bibliography."""

from __future__ import annotations

import argparse
import csv
import string
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from docx import Document
from docx.shared import Pt


ASCII_SUFFIXES = string.ascii_lowercase


@dataclass
class Row:
    raw: dict[str, str]
    language: str
    entry_type: str
    authors: list[str]
    authors_sort: list[str]
    editors: list[str]
    editors_sort: list[str]
    year: str
    title: str
    container_title: str
    volume: str
    issue: str
    pages: str
    publisher: str
    place: str
    doi: str
    url: str
    author_key: str = ""
    primary_sort: str = ""
    year_suffix: str = ""

    @property
    def year_display(self) -> str:
        return f"{self.year}{self.year_suffix}" if self.year else self.year_suffix


def split_people(value: str) -> list[str]:
    if not value:
        return []
    return [part.strip() for part in value.split("|") if part.strip()]


def normalize_text(value: str) -> str:
    return " ".join(value.strip().lower().split())


def normalize_language(value: str) -> str:
    value = normalize_text(value)
    if value in {"ja", "japanese", "jp", "日本語"}:
        return "ja"
    return "en"


def english_name_parts(name: str) -> tuple[str, str]:
    if "," in name:
        family, given = [part.strip() for part in name.split(",", 1)]
        return family, given
    parts = name.split()
    if not parts:
        return "", ""
    if len(parts) == 1:
        return parts[0], ""
    return parts[-1], " ".join(parts[:-1])


def initials(given: str) -> str:
    chunks = []
    for token in given.replace("-", " ").split():
        if token:
            chunks.append(token[0].upper() + ".")
    return " ".join(chunks)


def format_en_person(name: str) -> str:
    family, given = english_name_parts(name)
    if not family:
        return name.strip()
    initial_block = initials(given)
    if initial_block:
        return f"{family}, {initial_block}"
    return family


def format_person_list(lang: str, names: list[str]) -> str:
    if not names:
        return ""
    if lang == "ja":
        if len(names) <= 20:
            return "・".join(names)
        return "・".join(names[:19]) + "…" + names[-1]

    formatted = [format_en_person(name) for name in names]
    if len(formatted) <= 20:
        if len(formatted) == 1:
            return formatted[0]
        if len(formatted) == 2:
            return f"{formatted[0]}, & {formatted[1]}"
        return ", ".join(formatted[:-1]) + f", & {formatted[-1]}"
    head = ", ".join(formatted[:19])
    return f"{head}, ... {formatted[-1]}"


def first_author_sort_key(lang: str, names: list[str], sort_names: list[str]) -> str:
    if sort_names:
        return normalize_text(sort_names[0])
    if not names:
        return ""
    if lang == "ja":
        return normalize_text(names[0])
    family, _ = english_name_parts(names[0])
    return normalize_text(family or names[0])


def combined_author_key(lang: str, names: list[str], sort_names: list[str]) -> str:
    base = sort_names if sort_names else names
    if lang == "en":
        normalized = []
        for name in base:
            family, given = english_name_parts(name)
            normalized.append(normalize_text(f"{family} {given}".strip()))
        return "|".join(normalized)
    return "|".join(normalize_text(name) for name in base)


def normalize_doi(doi: str) -> str:
    doi = doi.strip()
    if not doi:
        return ""
    doi = doi.removeprefix("https://doi.org/").removeprefix("http://doi.org/")
    doi = doi.removeprefix("doi:")
    return f"https://doi.org/{doi.strip()}"


def trailing_period(text: str, lang: str) -> str:
    if not text:
        return text
    terminal = "．" if lang == "ja" else "."
    if text.endswith(("．", ".", "!", "?", "。")):
        return text
    return text + terminal


def wrap_year(row: Row) -> str:
    if row.language == "ja":
        return f"（{row.year_display}）"
    return f"({row.year_display})"


def format_editors(row: Row) -> str:
    if not row.editors:
        return ""
    if row.language == "ja":
        return f"{format_person_list('ja', row.editors)}（編）"
    if len(row.editors) == 1:
        return f"{format_person_list('en', row.editors)} (Ed.)"
    return f"{format_person_list('en', row.editors)} (Eds.)"


def format_article(row: Row) -> str:
    authors = format_person_list(row.language, row.authors)
    year = wrap_year(row)
    title = trailing_period(row.title, row.language)
    container = row.container_title
    if row.language == "ja":
        vol_issue = ""
        if row.volume:
            vol_issue = f"，{row.volume}"
            if row.issue:
                vol_issue += f"({row.issue})"
        pages = f"，{row.pages}" if row.pages else ""
        tail = normalize_doi(row.doi) or row.url.strip()
        ref = trailing_period(f"{authors}{year}．{title}{container}{vol_issue}{pages}", "ja")
        if tail:
            return f"{ref} {tail}"
        return ref

    vol_issue = ""
    if row.volume:
        vol_issue = f", {row.volume}"
        if row.issue:
            vol_issue += f"({row.issue})"
    pages = f", {row.pages}" if row.pages else ""
    tail = normalize_doi(row.doi) or row.url.strip()
    ref = f"{authors} {year}. {row.title}. {container}{vol_issue}{pages}"
    ref = trailing_period(ref, "en")
    if tail:
        ref += f" {tail}"
    return ref


def format_book(row: Row) -> str:
    authors = format_person_list(row.language, row.authors)
    year = wrap_year(row)
    publisher = row.publisher or row.place
    if row.language == "ja":
        ref = f"{authors}{year}．{row.title}．{publisher}"
        return trailing_period(ref, "ja")
    ref = f"{authors} {year}. {row.title}. {publisher}"
    ref = trailing_period(ref, "en")
    tail = normalize_doi(row.doi) or row.url.strip()
    if tail:
        ref += f" {tail}"
    return ref


def format_chapter(row: Row) -> str:
    authors = format_person_list(row.language, row.authors)
    year = wrap_year(row)
    editors = format_editors(row)
    pages = row.pages.strip()
    if row.language == "ja":
        book = row.container_title
        pp = f"（pp. {pages}）" if pages else ""
        ref = f"{authors}{year}．{row.title}．{editors} {book}{pp}．{row.publisher}"
        return trailing_period(ref, "ja")

    book = row.container_title
    in_block = f"In {editors}, " if editors else "In "
    pp = f" (pp. {pages})" if pages else ""
    ref = f"{authors} {year}. {row.title}. {in_block}{book}{pp}. {row.publisher}"
    ref = trailing_period(ref, "en")
    tail = normalize_doi(row.doi) or row.url.strip()
    if tail:
        ref += f" {tail}"
    return ref


def format_report_like(row: Row) -> str:
    authors = format_person_list(row.language, row.authors)
    year = wrap_year(row)
    publisher = row.publisher or row.container_title
    url = normalize_doi(row.doi) or row.url.strip()
    if row.language == "ja":
        ref = trailing_period(f"{authors}{year}．{row.title}．{publisher}", "ja")
    else:
        ref = f"{authors} {year}. {row.title}. {publisher}"
        ref = trailing_period(ref, "en")
    if url:
        ref += f" {url}"
    return ref


def format_row(row: Row) -> str:
    if row.entry_type == "article-journal":
        return format_article(row)
    if row.entry_type == "book":
        return format_book(row)
    if row.entry_type == "chapter":
        return format_chapter(row)
    if row.entry_type in {"report", "webpage", "thesis"}:
        return format_report_like(row)
    return row.raw.get("formatted_reference", "").strip() or format_report_like(row)


def sort_tuple(row: Row) -> tuple:
    year_num = int(row.year[:4]) if row.year[:4].isdigit() else 9999
    return (
        row.primary_sort,
        row.author_key,
        year_num,
        normalize_text(row.title),
    )


def load_rows(path: Path) -> list[Row]:
    rows: list[Row] = []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        for raw in reader:
            row = Row(
                raw=raw,
                language=normalize_language(raw.get("language", "")),
                entry_type=normalize_text(raw.get("entry_type", "")) or "report",
                authors=split_people(raw.get("authors", "")),
                authors_sort=split_people(raw.get("authors_sort", "")),
                editors=split_people(raw.get("editors", "")),
                editors_sort=split_people(raw.get("editors_sort", "")),
                year=raw.get("year", "").strip(),
                title=raw.get("title", "").strip(),
                container_title=raw.get("container_title", "").strip(),
                volume=raw.get("volume", "").strip(),
                issue=raw.get("issue", "").strip(),
                pages=raw.get("pages", "").strip(),
                publisher=raw.get("publisher", "").strip(),
                place=raw.get("place", "").strip(),
                doi=raw.get("doi", "").strip(),
                url=raw.get("url", "").strip(),
            )
            row.primary_sort = first_author_sort_key(row.language, row.authors, row.authors_sort)
            row.author_key = combined_author_key(row.language, row.authors, row.authors_sort)
            rows.append(row)
    return rows


def apply_year_suffixes(rows: list[Row]) -> None:
    grouped: defaultdict[tuple[str, str, str], list[Row]] = defaultdict(list)
    for row in rows:
        grouped[(row.language, row.author_key, row.year)].append(row)

    for group in grouped.values():
        if len(group) <= 1:
            continue
        group.sort(key=lambda item: normalize_text(item.title))
        for index, row in enumerate(group):
            if index < len(ASCII_SUFFIXES):
                row.year_suffix = ASCII_SUFFIXES[index]
            else:
                row.year_suffix = f"x{index + 1}"


def wrap_reference(text: str, width: int, indent: int) -> str:
    if width <= 0:
        return text
    import textwrap

    return textwrap.fill(
        text,
        width=width,
        subsequent_indent=" " * indent,
        break_long_words=False,
        break_on_hyphens=True,
    )


def write_output(
    rows: Iterable[Row],
    path: Path,
    title: str,
    width: int,
    indent: int,
    include_title: bool,
) -> None:
    body = [wrap_reference(format_row(row), width=width, indent=indent) for row in rows]
    lines: list[str] = []
    if include_title:
        lines.extend([title, ""])
    lines.extend(body)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_docx_output(
    rows: Iterable[Row],
    path: Path,
    title: str,
    include_title: bool,
) -> None:
    document = Document()

    style = document.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(10.5)

    if include_title:
        heading = document.add_paragraph()
        heading.add_run(title)

    for row in rows:
        paragraph = document.add_paragraph()
        paragraph.paragraph_format.left_indent = Pt(20)
        paragraph.paragraph_format.first_line_indent = Pt(-20)
        paragraph.add_run(format_row(row))

    document.save(path)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Format an unordered CSV into a 心理学研究-style bibliography."
    )
    parser.add_argument("--input", required=True, help="Input CSV path")
    parser.add_argument("--output", required=True, help="Output text path")
    parser.add_argument("--title", default="引用文献", help="Section title to print at the top")
    parser.add_argument(
        "--no-title",
        action="store_true",
        help="Do not print the bibliography section title",
    )
    parser.add_argument(
        "--wrap-width",
        type=int,
        default=0,
        help="Target line width for hanging-indent formatting; 0 disables wrapping",
    )
    parser.add_argument(
        "--indent",
        type=int,
        default=4,
        help="Number of spaces to use for hanging indentation",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    input_path = Path(args.input)
    output_path = Path(args.output)

    if not input_path.exists():
        print(f"Input file not found: {input_path}", file=sys.stderr)
        return 1

    rows = load_rows(input_path)
    apply_year_suffixes(rows)
    rows.sort(key=sort_tuple)
    if output_path.suffix.lower() == ".docx":
        write_docx_output(
            rows,
            output_path,
            title=args.title,
            include_title=not args.no_title,
        )
    else:
        write_output(
            rows,
            output_path,
            title=args.title,
            width=args.wrap_width,
            indent=args.indent,
            include_title=not args.no_title,
        )
    print(f"Wrote {len(rows)} references to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
