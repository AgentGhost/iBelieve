"""Generate word-level comparisons of successive German revisions."""
from collections import Counter
from difflib import SequenceMatcher
from html import escape
from pathlib import Path
import re

from ui import GERMAN, asset_url, icon, page, switch

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "docs/revisions"
TOKEN_RE = re.compile(r'\s+|\w+|[^\w\s]')


def load(path):
    lines = path.read_text("utf-8-sig").splitlines()
    if lines and lines[0].startswith("# "):
        lines.pop(0)
    # Early editions put the opening paragraph directly under the heading.
    paragraphs = []
    for group in re.split(r"\n\s*\n", "\n".join(lines)):
        title, _, rest = group.strip().partition("\n")
        if heading(title):
            paragraphs.append(title.strip())
            group = rest
        if group.strip():
            paragraphs.append(group.strip())
    return paragraphs


def heading(text):
    return bool(re.match(r"^\d+\. ", text))


def diff_inline(before, after):
    left, right = TOKEN_RE.findall(before), TOKEN_RE.findall(after)
    pieces = []
    for tag, i, end, j, stop in SequenceMatcher(None, left, right, autojunk=False).get_opcodes():
        old = escape("".join(left[i:end]))
        new = escape("".join(right[j:stop]))
        if tag == "equal":
            pieces.append(old)
        else:
            if old:
                pieces.append(f"<del>{old}</del>")
            if old and new:
                pieces.append('<span class="replacement" aria-hidden="true"> → </span>')
            if new:
                pieces.append(f"<ins>{new}</ins>")
    return "".join(pieces)


def align(before, after):
    """Match related paragraphs in order, leaving space for whole new sections."""
    def words(text):
        return Counter(re.findall(r"[^\W\d_]+", text.lower()))

    left, right = list(map(words, before)), list(map(words, after))
    scores = [[0.0] * (len(after) + 1) for _ in range(len(before) + 1)]
    pairs = set()
    for i, a in enumerate(left, 1):
        for j, b in enumerate(right, 1):
            best = max(scores[i - 1][j], scores[i][j - 1])
            if heading(before[i - 1]) == heading(after[j - 1]):
                total = sum(a.values()) + sum(b.values())
                similarity = 2 * sum((a & b).values()) / max(1, total)
                match = scores[i - 1][j - 1] + similarity
                if similarity >= .38 and match > best:
                    pairs.add((i, j))
                    best = match
            scores[i][j] = best
    result = []
    i, j = len(before), len(after)
    while i or j:
        if (i, j) in pairs:
            result.append((before[i - 1], after[j - 1]))
            i -= 1
            j -= 1
        elif j and (not i or scores[i][j - 1] >= scores[i - 1][j]):
            result.append(("", after[j - 1]))
            j -= 1
        else:
            result.append((before[i - 1], ""))
            i -= 1
    return reversed(result)


def comparison_key(en=False):
    if en:
        return '<div class="legend"><ins>Added</ins><del>Removed</del></div>'
    return '<div class="legend"><ins>Ergänzt</ins><del>Entfernt</del></div>'


def revision_chooser(numbers, new, en=False):
    def field(name, label, selected):
        options = "".join(f'<option value="{n}"{" selected" if n == selected else ""}>Revision {n}</option>'
                          for n in numbers)
        return f'<label>{label}<select name="{name}">{options}</select></label>'

    old = numbers[max(0, numbers.index(new) - 1)]
    return f"""<form class="chooser" action="vergleich.html">
        {field("von", "From" if en else "Von", old)}
        {field("bis", "To" if en else "Bis", new)}
        <button class="action">{"Compare" if en else "Vergleichen"}</button>
      </form>"""


def dynamic_comparison(numbers):
    title = "Revisionen vergleichen"
    content = f"""<main class="wrap comparison" id="inhalt" tabindex="-1">
      <a class="action" href="{GERMAN}#verlauf">{icon('left')}Zum Versionsverlauf</a>
      <h1>{title}</h1>
      {revision_chooser(numbers, numbers[-1])}
      <p class="stats" role="status">Für die freie Auswahl ist JavaScript erforderlich.</p>
      <a class="fallback action" href="glaubensgrundlagen-diff.html">Letzten Vergleich öffnen</a>
      <div class="diff-tools" hidden>{comparison_key()}
        <div hidden class="filter">{switch("Nur Änderungen", "changes-only")}</div>
      </div>
      <div class="diff-text"></div>
      <p class="empty" hidden>Beide Fassungen haben denselben Wortlaut.</p>
    </main>
    <script defer src="{asset_url('compare.js')}"></script>"""
    return page(title, content, "history", credit='<span id="originals"></span>')


def build(old, new, output):
    before, after = [load(SOURCES / f"rev{n}.md") for n in (old, new)]
    blocks = []
    stats = Counter()
    for a, b in align(before, after):
        tag = "h2" if heading(a or b) else "p"
        css = ""
        if a == b:
            stats["gleich"] += 1
            css = ' class="equal"'
        elif not a or not b:
            stats["ergänzt" if b else "entfernt"] += 1
            css = ' class="whole"'
        else:
            stats["geändert"] += 1
        blocks.append(f'<{tag}{css}>{diff_inline(a, b)}</{tag}>')
    title = f"Revision {old} → {new}"
    summary = " · ".join(f"{stats[k]} {k}" for k in ("ergänzt", "entfernt", "geändert", "gleich"))
    filter_control = switch("Nur Änderungen", "changes-only") if stats["gleich"] else ""
    content = f"""<main class="wrap comparison" id="inhalt" tabindex="-1">
      <a class="action" href="{GERMAN}#verlauf">{icon('left')}Zum Versionsverlauf</a>
      <h1>{title}</h1>
      <a class="action" href="vergleich.html?von={old}&amp;bis={new}">Andere Revisionen vergleichen</a>
      <p class="stats">Absätze und Überschriften · {summary}</p>
      <div class="diff-tools">{comparison_key()}
        <div hidden class="filter">{filter_control}</div>
      </div>
      <div class="diff-text">{chr(10).join(blocks)}</div>
      <p class="empty" hidden>Beide Fassungen haben denselben Wortlaut.</p>
    </main>"""
    sources = " · ".join(f'<a href="docs/revisions/rev{n}.md">Original der Revision {n}</a>' for n in (old, new))
    output.write_text(page(title, content, "history", credit=sources), encoding="utf-8")


if __name__ == "__main__":
    revisions = sorted(int(p.stem[3:]) for p in SOURCES.glob("rev*.md") if p.stem[3:].isdigit())
    for old, new in zip(revisions, revisions[1:]):
        build(old, new, ROOT / f"vergleich-{old}-{new}.html")
    build(*revisions[-2:], ROOT / "glaubensgrundlagen-diff.html")
