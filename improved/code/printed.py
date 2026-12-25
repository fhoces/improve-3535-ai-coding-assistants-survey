"""Reads the printed values from the text layer of the paper's PDF. No printed value is typed here."""
import difflib
import re
import fitz  # PyMuPDF


def _page(doc, caption):
    hits = [p for p in doc if caption in p.get_text()]
    if len(hits) != 1:
        raise SystemExit("STOP: page not found once for " + caption)
    return hits[0]


def _squeeze(s):
    return re.sub(r"\s", "", s)


def _numbers(page, pattern, y_max):
    """(x, y, text) of every line that is only a number, above y_max."""
    out = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = _squeeze("".join(s["text"] for s in l["spans"]))
            if re.fullmatch(pattern, t) and l["bbox"][1] < y_max:
                out.append((l["bbox"][0], l["bbox"][1], t))
    return out


def _percents(page, y_max):
    """The whole numbers written inside the bars. The marks of the axis are in a larger type,
    and the numbers of the legend begin with a space."""
    pts = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            raw = "".join(s["text"] for s in l["spans"])
            if re.fullmatch(r"\d+", _squeeze(raw)) and raw[0] != " " and l["bbox"][1] < y_max:
                pts.append((l["spans"][0]["size"], l["bbox"][0], l["bbox"][1], _squeeze(raw)))
    small = min(p[0] for p in pts)
    return [p[1:] for p in pts if p[0] < small + 0.2]


def _caption_y(page, caption):
    return page.search_for(caption)[0].y0


def _rows(points, tol=4):
    rows = []
    for x, y, t in sorted(points, key=lambda p: p[1]):
        if rows and abs(rows[-1][0] - y) < tol:
            rows[-1][1].append((x, t))
        else:
            rows.append([y, [(x, t)]])
    return [[t for _, t in sorted(r)] for _, r in rows]


def read(pdf_path):
    doc = fitz.open(pdf_path)
    text = "\n".join(p.get_text() for p in doc)
    out = {}
    one = lambda pat: re.findall(pat, text)
    grab = {"main_tests": r"Generating tests, with as many as (\d+\.\d)% of\s+the respondents",
            "main_code": r"ating the new code \((\d+\.\d)%\)",
            "respondents": r"the final data consisted of (\d+) responses",
            "any_tool": r"Overall, (\d+\.\d)% of the respondents mentioned"}
    for k, pat in grab.items():
        v = one(pat)
        if len(v) != 1:
            raise SystemExit("STOP: printed value not found once: " + k)
        out[k] = v[0]
    # Figure 4: 44 bars, then 44 labels, in the same order
    t = _page(doc, "Figure 4: The").get_text().split("Figure 4: The")[0]
    lines = [_squeeze(l) for l in t.split("\n")]
    out["fig4"] = [l for l in lines if re.fullmatch(r"\d+\.\d", l)]
    # the text layer breaks a label after each letter m; those pieces are joined again
    labels, broken = [], False
    for l in lines:
        if not l or re.fullmatch(r"\d+(\.\d)?", l):
            continue
        if broken:
            labels[-1] += l
        else:
            labels.append(l)
        broken = l[-1] in "mM"
    # the piece "ideas" follows a break; the labels end where the axis title begins
    out["fig4_labels"] = labels[:[i for i, l in enumerate(labels) if l.startswith("Respondents")][0]]
    p = _page(doc, "Figure 1: The tools")
    out["fig1"] = _rows(_numbers(p, r"\d+\.\d", _caption_y(p, "Figure 1: The")))
    p = _page(doc, "Figure 2: General")
    out["fig2"] = _rows(_percents(p, _caption_y(p, "Figure 2: General")))
    p = _page(doc, "Figure 3: The general")
    pts = _percents(p, _caption_y(p, "Figure 3: The"))
    # three panels side by side, split at the two widest empty strips between the numbers
    xs = sorted({round(x) for x, _, _ in pts})
    gaps = sorted(sorted(zip(xs, xs[1:]), key=lambda g: g[0] - g[1])[:2])
    cuts = [0] + [g[1] for g in gaps] + [10 ** 6]
    panels = [_rows([q for q in pts if cuts[i] <= round(q[0]) < cuts[i + 1]]) for i in range(3)]
    # which question a panel shows is read from the title above it, from left to right
    where = {}
    for b in p.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = _squeeze("".join(s["text"] for s in l["spans"]))
            for key, word in (("enjoy", "orenjoyable"), ("easy", "oreasy"), ("delegate", "oulddelegat")):
                if t.endswith(word) and l["bbox"][1] < _caption_y(p, "Figure 3: The"):
                    where[key] = l["bbox"][0]
    if len(where) != 3:
        raise SystemExit("STOP: the three panel titles of Figure 3 were not found")
    out["fig3"] = dict(zip(sorted(where, key=where.get), panels))
    t = _page(doc, "Table 1:").get_text().split("NL artifacts")
    block = t[0].split("Eas. / Del.")[-1] + t[1][:20]
    out["table1"] = re.findall(r"-?\d\.\d\d", block)
    return out


def likeness(label, printed_label):
    a = _squeeze(re.sub(r"<[^>]+>", "", label)).lower()
    return difflib.SequenceMatcher(None, a, printed_label.lower(), autojunk=False).ratio()
