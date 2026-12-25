"""Our own code (not the authors'). Computes the survey shares from the posted answers.
Nothing of the questionnaire is typed here beyond a few key words that locate columns."""
import csv, io, math, re, zipfile
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from scipy import stats

ACTIVITIES = [("features", "new features"), ("tests", "with tests"), ("bugs", "bugs"),
              ("refactoring", "refactoring"), ("artifacts", "artifacts")]
SCALES = [("enjoy", "enjoyable"), ("easy", "easy"), ("delegate", "delegate")]
QUALITIES = ["usable", "accurate", "aligned", "secure"]          # order of Figure 2
USE_LEVELS = [r"^Don.t know", r"^Heard", r"^Tried", r"occasionally$", r"regularly$"]  # order of Figure 1


def load(zip_path):
    with zipfile.ZipFile(zip_path) as z:
        names = [n for n in z.namelist() if n.split("/")[-1] == "data.csv"]
        if len(names) != 1:
            raise SystemExit("STOP: data.csv not found once in the authors' zip file")
        rows = list(csv.reader(io.StringIO(z.read(names[0]).decode("utf-8-sig"))))
    head, body = rows[0], rows[1:]
    if any(len(r) != len(head) for r in body):
        raise SystemExit("STOP: rows of unequal length in data.csv")
    return head, body


def half_up(x, digits):
    """Ordinary rounding of an exact fraction."""
    q = Decimal(1).scaleb(-digits)
    return (Decimal(x.numerator) / Decimal(x.denominator)).quantize(q, ROUND_HALF_UP)


def two_step(x):
    """Diagnostic only: first two decimals, then one."""
    return half_up(x, 2).quantize(Decimal("0.1"), ROUND_HALF_UP)


def stage_columns(head):
    """The 44 tick-box columns: (activity, number of the bar, label in the file, column)."""
    out = []
    for name, words in ACTIVITIES:
        n = 0
        for j, h in enumerate(head):
            m = re.match(r"(.*?):+\s*When (.*?), in which", h, re.S)
            if not m or words not in m.group(2) or re.search(r"\.\d+$", h):
                continue                      # a header that ends in .1 is the written-in text of "Other"
            n += 1
            out.append((name, n, m.group(1), j))
    return out


def without_entry(head, body):
    """Respondents with every box of an activity empty, "None of the above" included, over the five activities.
    When this is 0, an empty box means "not ticked" and never "question not answered"."""
    cols = {}
    for a, _, _, j in stage_columns(head):
        cols.setdefault(a, []).append(j)
    return sum(all(r[j] == "" for j in c) for c in cols.values() for r in body)


def tool_columns(head):
    return [j for j, h in enumerate(head) if "experience with the following AI tools" in h]


def figure4(head, body, n=None):
    n = n or len(body)
    return [dict(activity=a, bar=b, label=lab, ticked=sum(r[j] != "" for r in body), n=n,
                 share=Fraction(100 * sum(r[j] != "" for r in body), n))
            for a, b, lab, j in stage_columns(head)]


def figure1(head, body):
    out = []
    for t, j in enumerate(tool_columns(head), 1):
        cells = [r[j] for r in body]
        counts = [sum(bool(re.search(p, c)) for c in cells) for p in USE_LEVELS]
        if sum(counts) != len(cells):
            raise SystemExit("STOP: an answer on tools is outside the five levels")
        out += [dict(tool=t, level=k, count=c, share=Fraction(100 * c, len(body)))
                for k, c in enumerate(counts, 1)]
    return out


def any_tool(head, body, levels=(4, 5)):
    cols = tool_columns(head)
    pats = [USE_LEVELS[k - 1] for k in levels]
    c = sum(any(re.search(p, r[j]) for j in cols for p in pats) for r in body)
    return c, Fraction(100 * c, len(body))


def scale_shares(body, j):
    v = [r[j] for r in body]
    if set(v) - set("12345"):
        raise SystemExit("STOP: an answer on a scale is not 1 to 5")
    return [Fraction(100 * v.count(k), len(v)) for k in "12345"]


def figure2(head, body):
    out = {}
    for q in QUALITIES:
        cols = [j for j, h in enumerate(head) if h.strip().lower().startswith(q)]
        if len(cols) != 1:
            raise SystemExit("STOP: column of a code quality not found once")
        out[q] = scale_shares(body, cols[0])
    return out


def activity_scales(head):
    """The three 1-to-5 questions stand just before the stages of their activity."""
    first = {}
    for a, b, _, j in stage_columns(head):
        if b == 1:
            first[a] = j
    out = {}
    for a, j in first.items():
        for (s, word), k in zip(SCALES, (j - 3, j - 2, j - 1)):
            if word not in head[k]:
                raise SystemExit("STOP: the scale questions are not where expected")
            out[a, s] = k
    return out


def figure3(head, body):
    return {k: scale_shares(body, j) for k, j in activity_scales(head).items()}


def table1(head, body):
    c = activity_scales(head)
    get = lambda a, s: [int(r[c[a, s]]) for r in body]
    out = []
    for a, _ in ACTIVITIES:
        for s in ("enjoy", "easy"):
            r = stats.spearmanr(get(a, s), get(a, "delegate"))
            out.append(dict(activity=a, pair=s + "/delegate", r=float(r.statistic), p=float(r.pvalue)))
    return out
