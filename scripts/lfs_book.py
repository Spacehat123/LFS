#!/usr/bin/env python3
"""Query and extract sections from LFS-SYSD-BOOK-13.1.pdf using pdftotext -layout.

Uses `pdftotext -layout` so trailing hyphens (e.g. `g++ -x c++ -`, `su -`) and
code indentation are preserved verbatim.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

BOOK_TO_PDF_OFFSET = 19  # Book page 1 == PDF page 20
TOC_PDF_START = 3
TOC_PDF_END = 7


def find_pdf(explicit: str | None) -> Path:
    if explicit:
        p = Path(explicit)
        if p.is_file():
            return p
        raise FileNotFoundError(f"PDF not found at --pdf path: {p}")
    candidates: list[Path] = []
    env_pdf = os.environ.get("LFS_BOOK_PDF")
    if env_pdf:
        candidates.append(Path(env_pdf))
    script_dir = Path(__file__).resolve().parent
    candidates.extend(
        [
            Path.cwd() / "LFS-SYSD-BOOK-13.1.pdf",
            script_dir.parent.parent / "LFS-SYSD-BOOK-13.1.pdf",
            script_dir.parent / "assets" / "LFS-SYSD-BOOK-13.1.pdf",
        ]
    )
    for path in candidates:
        if path.is_file():
            return path
    raise FileNotFoundError(
        "Could not locate LFS-SYSD-BOOK-13.1.pdf. Pass --pdf PATH or set LFS_BOOK_PDF."
    )


def pdftotext_pages(pdf: Path, first: int | None = None, last: int | None = None) -> list[str]:
    if not shutil.which("pdftotext"):
        raise RuntimeError("pdftotext binary not found in PATH")
    cmd = ["pdftotext", "-layout"]
    if first is not None:
        cmd.extend(["-f", str(first)])
    if last is not None:
        cmd.extend(["-l", str(last)])
    cmd.extend([str(pdf), "-"])
    out = subprocess.check_output(cmd, text=True, errors="replace")
    pages = out.split("\x0c")
    if pages and pages[-1] == "":
        pages.pop()
    return pages


def parse_toc(pdf: Path) -> list[dict]:
    pages = pdftotext_pages(pdf, TOC_PDF_START, TOC_PDF_END)
    entries: list[dict] = []
    pattern = re.compile(
        r"^((?:[IVX]+|\d+)\.(?:\d+\.)?|[A-D]\.(?:\d+\.)?)\s+(.*?)\s+\.{2,}\s*(\d+|[ivx]+)\s*$"
    )
    for line in "\n".join(pages).splitlines():
        m = pattern.match(line.strip())
        if not m:
            continue
        raw_num, title, book_pg = m.groups()
        num = raw_num.rstrip(".")
        if not book_pg.isdigit():
            continue
        bpage = int(book_pg)
        entries.append(
            {
                "num": num,
                "title": title.strip(),
                "book_page": bpage,
                "pdf_page": bpage + BOOK_TO_PDF_OFFSET,
            }
        )
    return entries


def cmd_toc(pdf: Path, chapter: str | None) -> int:
    entries = parse_toc(pdf)
    for e in entries:
        if chapter:
            if e["num"] != chapter and not e["num"].startswith(f"{chapter}."):
                continue
        print(f"{e['num']:8s} | {e['title']:62s} | book p.{e['book_page']:3d} | pdf p.{e['pdf_page']:3d}")
    return 0


def cmd_pages(pdf: Path, spec: str, use_pdf_pages: bool) -> int:
    if "-" in spec:
        a, b = spec.split("-", 1)
        start, end = int(a), int(b)
    else:
        start = end = int(spec)
    if not use_pdf_pages:
        start += BOOK_TO_PDF_OFFSET
        end += BOOK_TO_PDF_OFFSET
    pages = pdftotext_pages(pdf, start, end)
    for idx, text in enumerate(pages, start=start):
        book_p = idx - BOOK_TO_PDF_OFFSET
        print(f"=== PDF p.{idx} (Book p.{book_p}) ===")
        print(text.rstrip())
    return 0


def cmd_section(pdf: Path, sec: str) -> int:
    sec = sec.rstrip(".")
    entries = parse_toc(pdf)
    idx = next((i for i, e in enumerate(entries) if e["num"] == sec), None)
    if idx is None:
        print(f"Section '{sec}' not found in TOC. Run --toc to list valid sections.", file=sys.stderr)
        return 1
    cur = entries[idx]
    start_pdf = cur["pdf_page"]

    # Determine end pdf page from next sibling/higher entry with >= pdf_page
    nxt = None
    for cand in entries[idx + 1 :]:
        if "." in sec:
            # Stop at next section or next chapter
            nxt = cand
            break
        else:
            # Whole chapter: stop at next top-level chapter/part/appendix
            if "." not in cand["num"]:
                nxt = cand
                break
    end_pdf = nxt["pdf_page"] if nxt else 333
    if end_pdf < start_pdf:
        end_pdf = start_pdf

    pages = pdftotext_pages(pdf, start_pdf, end_pdf)
    full_text = []
    for p_offset, page_text in enumerate(pages):
        pdf_p = start_pdf + p_offset
        full_text.append(f"--- [Book p.{pdf_p - BOOK_TO_PDF_OFFSET} / PDF p.{pdf_p}] ---\n{page_text}")
    joined = "\n".join(full_text)

    # Trim before target heading and after next heading when distinct
    lines = joined.splitlines()
    start_pat = re.compile(rf"^\s*(?:Chapter\s+)?{re.escape(sec)}\.\s+")
    end_pat = (
        re.compile(rf"^\s*(?:Chapter\s+|Appendix\s+|Part\s+)?{re.escape(nxt['num'])}\.\s+")
        if nxt
        else None
    )
    s_idx = 0
    for i, line in enumerate(lines):
        if start_pat.match(line):
            s_idx = i
            break
    e_idx = len(lines)
    if end_pat:
        for i in range(s_idx + 1, len(lines)):
            if end_pat.match(lines[i]):
                e_idx = i
                # Trim trailing page header/separator right above next section
                while e_idx > s_idx and (
                    lines[e_idx - 1].strip() == ""
                    or lines[e_idx - 1].startswith("--- [Book p.")
                    or lines[e_idx - 1].strip() == "Linux From Scratch - Version 13.1-systemd"
                ):
                    e_idx -= 1
                break

    print("\n".join(lines[s_idx:e_idx]).strip())
    return 0


def cmd_search(pdf: Path, query: str, max_hits: int) -> int:
    entries = parse_toc(pdf)
    pages = pdftotext_pages(pdf)
    q = query.lower()
    hits = 0

    def section_for_pdf_page(pno: int) -> str:
        best = "Preface/Frontmatter"
        for e in entries:
            if e["pdf_page"] <= pno:
                best = f"{e['num']} {e['title']}"
            else:
                break
        return best

    for p_idx, page_text in enumerate(pages, start=1):
        if TOC_PDF_START <= p_idx <= TOC_PDF_END:
            continue
        lines = page_text.splitlines()
        for l_idx, line in enumerate(lines):
            if q in line.lower():
                sec = section_for_pdf_page(p_idx)
                book_p = p_idx - BOOK_TO_PDF_OFFSET
                print(f"[Book p.{book_p} / PDF p.{p_idx} | {sec}] {line.strip()}")
                hits += 1
                if hits >= max_hits:
                    print(f"... stopped after {max_hits} matches (use --max-hits to raise).")
                    return 0
    if hits == 0:
        print(f"No matches for '{query}'.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Query and extract sections from LFS-SYSD-BOOK-13.1.pdf"
    )
    parser.add_argument("--pdf", help="Path to LFS-SYSD-BOOK-13.1.pdf")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--toc", action="store_true", help="Print book table of contents with page numbers")
    group.add_argument("--section", help="Extract a section or chapter by number (e.g. 8.5, 10.3, 7)")
    group.add_argument("--pages", help="Extract book page or range (e.g. 269 or 269-275)")
    group.add_argument("--search", help="Case-insensitive search across the book")
    parser.add_argument("--chapter", help="Filter --toc by chapter/appendix number (e.g. 8)")
    parser.add_argument("--pdf-pages", action="store_true", help="Treat --pages as 1-based physical PDF pages")
    parser.add_argument("--max-hits", type=int, default=40, help="Max results for --search (default: 40)")
    args = parser.parse_args()

    pdf = find_pdf(args.pdf)
    if args.toc:
        return cmd_toc(pdf, args.chapter)
    if args.section:
        return cmd_section(pdf, args.section)
    if args.pages:
        return cmd_pages(pdf, args.pages, args.pdf_pages)
    if args.search:
        return cmd_search(pdf, args.search, args.max_hits)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
