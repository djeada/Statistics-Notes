"""Check the notes and notebooks for the mistakes that are easy to miss by eye.

    python tools/check_docs.py                 # everything
    python tools/check_docs.py regression kriging  # only paths containing these strings

Notes: repository links resolve, every plot is used, code fences and $$ blocks
balance, $$ stands on its own line, and formulas are written so that GitHub
renders them. Notebooks: valid, executed top to bottom,
free of error output, and explained in Markdown.
"""

import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
OWN = re.compile(
    r"https://(?:github\.com/djeada/Statistics-Notes/(?:raw/refs/heads|blob|raw|tree)"
    r"|raw\.githubusercontent\.com/djeada/Statistics-Notes(?:/refs/heads)?)/main/([^)\s\"#]+)"
)
ANCHOR = re.compile(r"github\.com/djeada/Statistics-Notes/blob/main/([^)\s\"#]+\.md)#([^)\s\"]+)")
# GitHub reads $...$ and $$...$$ as Markdown first: "\\" and "\," lose a backslash there
# and "*" may start emphasis. Inside ```math fences nothing is touched.
MANGLED = re.compile(r"\\[!-/:-@\[-`{-~]|\*")
ITALICS = re.compile(
    r"[^\w\s]_[^\s_].*?[^\s_]_[^\w\s]"
)  # GitHub takes the text between two such underscores for italics
BREAK_BEFORE_RULE = re.compile(r"\\\\\s*\n\s*\\hline")
INLINE = re.compile(r"(?<![\\$])\$(?![$`])([^$]+?)(?<!\\)\$")
RELATIVE = re.compile(r"\]\((?!https?:|#|mailto:)([^)\s]+)\)")


def has_heading(path, anchor):
    """GitHub makes the anchor of a heading from its lower-case letters, digits, hyphens and spaces."""
    headings = re.findall(r"^#+ (.*)", path.read_text(), re.MULTILINE)
    return anchor in {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in headings}


def check_note(path):
    text = path.read_text()
    for target in OWN.findall(text):
        if not (ROOT / unquote(target)).exists():
            yield f"link to missing file: {target}"
    for target, anchor in ANCHOR.findall(text):
        if (ROOT / target).exists() and not has_heading(ROOT / target, anchor):
            yield f"link to missing heading: {target}#{anchor}"
    if "\\operatorname" in text:
        yield "GitHub does not allow \\operatorname: use \\mathrm"
    if BREAK_BEFORE_RULE.search(text):
        yield "GitHub needs \\hline on the same line as the row break before it"
    prose, in_code, in_math, in_details = [], False, False, False
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if "<details" in line or "</details" in line:
            in_details = "<details" in line
        if "$$" in line:
            if in_details and not in_math:
                yield f"line {number}: GitHub does not show $$ inside <details>: use a ```math fence"
            if line.strip() != "$$":
                yield f"line {number}: $$ must stand on its own line"
            in_math = not in_math
            continue
        if in_math and MANGLED.search(line):
            yield f"line {number}: GitHub garbles this formula: use a ```math fence"
        if not in_math:
            prose.append(line)
            text_only = re.sub(r"`[^`]*`", "`", line)
            if found := ITALICS.search(re.sub(r"\]\([^)]*\)", "", text_only)):
                yield f"line {number}: GitHub reads this as italics, use a plain letter or a ```math fence: {found[0][:80]}"
            for before, after in re.findall(r"(\S*)\$FORMULA\$(\S*)", INLINE.sub("$FORMULA$", text_only)):
                if (before and not before.endswith(("(", "**"))) or re.match(r"[A-Za-z0-9_]", after):
                    yield f"line {number}: GitHub needs a space or ( before a formula and no letter after it: {before}$...${after}"
            for formula in re.findall(INLINE.pattern + r"(?=\))", text_only):
                if formula.endswith(")"):
                    yield f"line {number}: GitHub does not show ${formula}$ before a closing bracket: end it with {{}}"
            for formula in INLINE.findall(re.sub(r"`[^`]*`", "", line)):
                if MANGLED.search(formula) or "&" in formula:
                    yield f"line {number}: GitHub garbles ${formula}$: write \\thinspace, \\ast or \\lbrace, and show matrices in a ```math fence"
            if len(re.findall(r"(?<!\\)\$", re.sub(r"`[^`]*`", "", line))) % 2:
                yield f"line {number}: unbalanced inline $"
    if in_code:
        yield "unclosed code fence"
    if in_math:
        yield "unclosed $$ block"
    for target in RELATIVE.findall("\n".join(prose)):
        if "course" not in path.relative_to(ROOT).parts:
            yield f"relative link (use an absolute GitHub link): {target}"
        elif not (path.parent / unquote(target)).exists():
            yield f"link to missing file: {target}"
    if "user-images.githubusercontent.com" in text or "github.com/user-attachments" in text:
        yield "external image: draw it with a script instead"
    if "![" not in text and "notes" in path.relative_to(ROOT).parts:
        yield "no figure"
    levels = [
        len(m)
        for m in re.findall(
            r"^(#{1,6}) ", re.sub(r"^```.*?^```", "", text, flags=re.DOTALL | re.MULTILINE), re.MULTILINE
        )
    ]
    if levels[:1] != [1] or levels.count(1) != 1 or (len(levels) > 1 and min(levels[1:]) != 2):
        yield "headings: one '# Title', then '##' sections"


def check_readme(path):
    text = path.read_text()
    for target in RELATIVE.findall(text) + re.findall(r'(?:href|src)="(?!https?:)([^"]+)"', text):
        name, _, anchor = unquote(target).partition("#")
        if not (path.parent / name).exists():
            yield f"link to missing file: {target}"
        elif anchor and not has_heading(path.parent / name, anchor):
            yield f"link to missing heading: {target}"


def check_notebook(path):
    cells = json.loads(path.read_text())["cells"]
    code = [c for c in cells if c["cell_type"] == "code" and "".join(c["source"]).strip()]
    if len(cells) - len(code) < 3:
        yield "fewer than three Markdown cells"
    if [c["execution_count"] for c in code] != list(range(1, len(code) + 1)):
        yield "not executed cleanly from top to bottom"
    for cell in code:
        images = [o for o in cell["outputs"] if "image/png" in o.get("data", {})]
        if "plt.show()" in "".join(cell["source"]) and not images:
            yield "a cell calls plt.show() but has no figure (executed with MPLBACKEND=Agg?)"
        for output in cell["outputs"]:
            if output["output_type"] == "error":
                yield f"error output: {output['ename']}"
            if output.get("name") == "stderr":
                yield f"stderr output: {''.join(output['text'])[:80]!r}"


def main(filters):
    def wanted(path):
        name = str(path.relative_to(ROOT))
        return not filters or any(f in name for f in filters)

    notes = [p for p in sorted((ROOT / "notes").rglob("*.md")) if p.name != "README.md"]
    folders = ("notes", "exercises", "notebooks", "scripts", "assets", "course", "quizzes", "flashcards")
    readmes = [ROOT / "README.md", *(p for f in folders for p in sorted((ROOT / f).rglob("README.md")))]
    exercises = [p for p in sorted((ROOT / "exercises").rglob("*.md")) if p.name != "README.md"]
    lessons = sorted((ROOT / "course").glob("*/t*.md"))
    books = [p for p in sorted((ROOT / "notebooks").rglob("*.ipynb")) if ".ipynb_checkpoints" not in p.parts]
    problems = [
        (p, message)
        for paths, check in (
            (readmes, check_readme),
            (notes + exercises + lessons, check_note),
            (books, check_notebook),
        )
        for p in filter(wanted, paths)
        for message in check(p)
    ]
    every_note = "\n".join(p.read_text() for p in notes + readmes)
    for plot in sorted((ROOT / "assets").glob("**/*.[ps][nv]g")):
        if wanted(plot) and f"/{plot.name}" not in every_note:
            problems.append((plot, "image is not used in any note"))
    for path, message in problems:
        print(f"{path.relative_to(ROOT)}: {message}")
    print(f"{len(problems)} problem(s)")
    return bool(problems)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
