#!/usr/bin/env python3
"""Check a final LaTeX log and optionally inspect its PDF with PyMuPDF."""

import argparse
from difflib import unified_diff
from pathlib import Path
import re
import sys
import unicodedata


LOG_PROBLEMS = re.compile(
    r"^! |^Missing character:|^Overfull \\[hv]box|^LaTeX Font Warning:"
    r"|^(?:Package (?:fontspec|xeCJK) Warning:)"
    r"|Reference .* undefined|Citation .* undefined|undefined (?:references|citations)"
    r"|multiply defined|Rerun to get cross.references right"
    r"|^Package rerunfilecheck Warning:|Package lecture Error:",
    re.MULTILINE | re.IGNORECASE,
)
LOG_WARNINGS = re.compile(r"^(?:LaTeX|Package \S+|Class \S+) Warning:")
LECTURE_LABEL = re.compile(
    r"^\\newlabel\{([^{}]+)\}\{\{([^{}]+)\}\{[^{}]*\}.*?"
    r"\{(lecture(?:definition|theorem|property|example|exercise|selftest))"
    r"((?:\.[^.{}]+)*)\.(\d+)\}\{"
)


def check_printed_numbers(aux):
    """Catch equal displayed numbers on distinct teaching block destinations."""
    seen = {}
    findings = []
    chapter = 0
    for number, line in enumerate(aux.read_text(errors="replace").splitlines(), 1):
        if line.startswith(r"\@writefile{toc}{\contentsline {chapter}"):
            chapter += 1
        match = LECTURE_LABEL.match(line)
        if not match:
            continue
        label, display, kind, scope, destination = match.groups()
        key = (kind, scope or chapter, display.strip())
        first_label, first_dest = seen.setdefault(key, (label, destination))
        if first_dest != destination:
            findings.append(f"{aux}:{number}: duplicate {kind} number {display} "
                            f"({first_label}, {label})")
    return findings


def check_log(path):
    findings = []
    notices = []
    lines = path.read_text(errors="replace").splitlines()
    for number, line in enumerate(lines, 1):
        if LOG_PROBLEMS.search(line):
            findings.append(f"{path}:{number}: {line.strip()}")
        elif LOG_WARNINGS.search(line):
            notices.append(f"{path}:{number}: {line.strip()}")
    if not any(line.startswith("Output written on ") for line in lines):
        findings.append(f"{path}: no successful output recorded in the log")
    aux = path.with_suffix(".aux")
    if aux.is_file():
        findings.extend(check_printed_numbers(aux))
    return findings, notices


def rgb(fill):
    return tuple(round(channel * 255) for channel in fill)


def normalize_title(title):
    return " ".join(unicodedata.normalize("NFC", title).split())


def expected_outline(path):
    rows = []
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        depth, tab, title = line.partition("\t")
        if not tab or not depth.isdecimal() or not title.strip():
            raise ValueError(f"{path}:{number}: expected level<TAB>bookmark title")
        level = int(depth)
        if level < 1 or level > (rows[-1][0] if rows else 0) + 1:
            raise ValueError(f"{path}:{number}: invalid outline hierarchy")
        rows.append((level, normalize_title(title)))
    return rows


def compare_sequence(label, expected, actual):
    if expected == actual:
        return []
    diff = unified_diff(list(map(str, expected)), list(map(str, actual)),
                        fromfile="expected", tofile="PDF", lineterm="", n=1)
    return [label + "\n" + "\n".join(diff)]


def target_position(pdf, link):
    page = link.get("page", -1)
    if not 0 <= page < len(pdf):
        return None
    point = link.get("to")
    if point is None:
        return page + 1, None
    # MuPDF reports named XYZ destinations in PDF coordinates and direct
    # GoTo destinations in page coordinates. Compare positions on the page.
    if link.get("nameddest"):
        point = point * pdf[page].transformation_matrix
    return page + 1, (round(point.x, 1), round(point.y, 1))


def check_navigation(pdf, outline, contents_pages, contents_depth=None):
    import fitz

    findings = []
    bookmarks = pdf.get_toc(simple=False)
    for level, title, page, link in bookmarks:
        if link.get("kind") in (fitz.LINK_NONE, fitz.LINK_GOTO, fitz.LINK_NAMED):
            if not 1 <= page <= len(pdf):
                findings.append(f"Unresolved bookmark: {title}")
    if outline is not None:
        actual = [(level, normalize_title(title)) for level, title, _, _ in bookmarks]
        findings.extend(compare_sequence("Bookmark hierarchy/title mismatch",
                                         expected_outline(outline), actual))
    if contents_pages is None:
        return findings
    match = re.fullmatch(r"(\d+)(?:-(\d+))?", contents_pages)
    if not match:
        raise ValueError("--contents-pages expects FIRST or FIRST-LAST (physical pages)")
    start, last = match.groups()
    first, last = int(start), int(last or start)
    if not 1 <= first <= last <= len(pdf):
        raise ValueError("--contents-pages outside the document")
    # A compact contents can share a page with the first actual topic. Only
    # the style's generated contents bookmark is a non-entry in its own list.
    expected = []
    for level, _, page, link in bookmarks:
        if page <= 0 or (contents_depth is not None and level > contents_depth):
            continue
        if first <= page <= last and link.get("nameddest", "").startswith("lecture.contents."):
            continue
        expected.append(target_position(pdf, link))
    actual = []
    for i in range(first - 1, last):
        # Wrapped titles and separately linked page numbers may produce
        # consecutive annotations with one destination.
        page_links = sorted(pdf[i].get_links(), key=lambda link: (round(link["from"].y0), link["from"].x0))
        for link in page_links:
            if link["kind"] == fitz.LINK_GOTO or "nameddest" in link:
                dest = target_position(pdf, link)
                if not actual or actual[-1] != dest:
                    actual.append(dest)
    if not expected or not actual:
        findings.append("No matched internal navigation on designated contents pages")
    findings.extend(compare_sequence("Printed contents links vs. bookmark destinations",
                                     expected, actual))
    return findings


def page_lines(page):
    # Exclude embedded image bytes. Keep independent lines even if their ink overlaps.
    for block in page.get_text("dict", flags=0)["blocks"]:
        for line in block.get("lines", []):
            if line["dir"] == (1.0, 0.0) and line["spans"]:
                text = "".join(span["text"] for span in line["spans"]).strip()
                if text:
                    yield line["bbox"], text


def header_overlap(lines, width):
    # The stock A4 header sits above the rule at y=49, outside the body.
    headers = [box for box, text in lines if 22 < box[1] and box[3] < 52 and len(text) > 1]
    for left in headers:
        for right in headers:
            if (left[0] < width / 3 < right[0] and right[2] > width * 2 / 3
                    and abs(left[3] - right[3]) < 2 and left[2] - right[0] > 2):
                return left[2] - right[0]
    return 0


def review_lines(lines, height, number, previous_list):
    """Heuristic review prompts only. Never edit or reject intentional short lines."""
    tails = []
    checkboxes = []
    for box, text in lines:
        if not 52 < box[1] < height - 47:
            continue
        if text.startswith("□"):
            checkboxes.append(box[1])
        # A physical line picked out of a formula or an isolated label is
        # not enough evidence of a wrapped paragraph.
        if re.fullmatch(r"[\u3400-\u9fff]{1,2}[。！？：；]", text) and any(
            11 < box[1] - prev[1] < 28 and abs(prev[0] - box[0]) < 52
            and prev[2] - prev[0] > 95 and re.search(r"[\u3400-\u9fff]", sentence)
            for prev, sentence in lines
        ):
            tails.append(f"{text} (y={box[1]:.0f})")
    notes = []
    if tails:
        notes.append(f"Review p.{number} 短尾行候选：{'、'.join(tails)}")
    if previous_list and checkboxes and min(checkboxes) < 100:
        notes.append(f"Review pp.{number - 1}–{number} 自测列表跨页，请核对分组。")
    return notes, bool(checkboxes and max(checkboxes) > height - 110)


def check_pdf(path, profile, outline=None, contents_pages=None, contents_depth=None,
              review_layout=False):
    try:
        import fitz
    except ImportError as error:
        raise RuntimeError("PDF checks use PyMuPDF. A log-only check works without it.") from error

    findings = []
    fonts = set()
    review = []
    previous_list = False
    paper = (244, 244, 240) if profile == "screen" else (255, 255, 255)
    with fitz.open(path) as pdf:
        if len(pdf) == 0:
            return [f"{path}: empty PDF"], []
        findings.extend(check_navigation(pdf, outline, contents_pages, contents_depth))
        for page in pdf:
            box = page.rect
            boundary = fitz.Rect(box.x0 - 1, box.y0 - 1, box.x1 + 1, box.y1 + 1)
            label = f"{path}: page {page.number + 1}"
            if profile or review_layout:
                lines = list(page_lines(page))
                if profile:
                    overlap = header_overlap(lines, box.width)
                    if overlap:
                        findings.append(f"{label}: overlapping running heads ({overlap:.1f} pt)")
                if review_layout:
                    hints, previous_list = review_lines(
                        lines, box.height, page.number + 1, previous_list)
                    review.extend(hints)
            spans = page.get_texttrace()
            fonts.update(span["font"] for span in spans if span["chars"])
            if any(span["chars"] and fitz.Rect(span["bbox"]) not in boundary for span in spans):
                findings.append(f"{label}: text extends outside the page")
            for link in page.get_links():
                if link["kind"] == fitz.LINK_GOTO or "nameddest" in link:
                    if not 0 <= link.get("page", -1) < len(pdf):
                        findings.append(f"{label}: internal destination outside the document")
            if profile:
                if abs(box.width - 595.28) > 1 or abs(box.height - 841.89) > 1:
                    findings.append(f"{label}: expected portrait A4")
                backgrounds = [
                    rgb(drawing["fill"]) for drawing in page.get_drawings()
                    if drawing.get("fill") and box in drawing["rect"] + (-1, -1, 1, 1)
                ]
                matches = paper in backgrounds
                if profile == "print" and not backgrounds:
                    # xdvipdfmx is free to leave the white background unpainted.
                    corners = (
                        fitz.Rect(box.x0 + 2, box.y0 + 2, box.x0 + 4, box.y0 + 4),
                        fitz.Rect(box.x1 - 4, box.y1 - 4, box.x1 - 2, box.y1 - 2),
                    )
                    matches = all(page.get_pixmap(clip=corner).pixel(0, 0) == paper
                                  for corner in corners)
                if not matches:
                    findings.append(f"{label}: expected page background {paper}")
        notes = [f"PDF: {len(pdf)} pages, {len(pdf.get_toc())} bookmarks.",
                 "Fonts: " + ", ".join(sorted(fonts))]
    return findings, notes + review


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path, help="final LaTeX build log")
    parser.add_argument("--pdf", type=Path, help="optionally check the generated PDF")
    parser.add_argument("--profile", choices=("screen", "print"),
                        help="also check the default A4 size and page color")
    parser.add_argument("--outline", type=Path, help="compare a planned UTF-8 TSV outline to PDF bookmarks")
    parser.add_argument("--contents-pages", help="compare internal links on single-column contents pages, e.g. 1-2, to bookmarks")
    parser.add_argument("--contents-depth", type=int, metavar="LEVEL",
                        help="deepest PDF bookmark level printed in the contents (root is 1); default: all levels")
    parser.add_argument("--review-layout", action="store_true",
                        help="flag short Chinese lines and split self-tests for human review")
    options = parser.parse_args()
    if options.contents_depth is not None and (not options.contents_pages or options.contents_depth < 1):
        parser.error("--contents-depth requires --contents-pages and a positive level")
    if (options.profile or options.outline or options.contents_pages or options.review_layout) and options.pdf is None:
        parser.error("--profile, --outline, --contents-pages and --review-layout require --pdf")
    try:
        findings, notices = check_log(options.log)
        if options.pdf:
            pdf_findings, pdf_notes = check_pdf(options.pdf, options.profile,
                                                options.outline, options.contents_pages,
                                                options.contents_depth, options.review_layout)
            findings.extend(pdf_findings)
            notices.extend(pdf_notes)
    except (OSError, RuntimeError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2

    for notice in notices:
        print(notice)
    for finding in findings:
        print(finding, file=sys.stderr)
    if findings:
        return 1
    print("Automatic checks passed." + (" Review the flagged layout candidates."
          if any(line.startswith("Review p") for line in notices) else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
