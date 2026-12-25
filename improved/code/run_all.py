"""One command: python3 code/run_all.py <inputs folder> [output folder]
Our own code. Counts the posted answers and compares the shares with the values printed in the paper."""
import csv, os, sys
from decimal import Decimal
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import survey as S
import printed as P

ZIP, PDF = "ai_assistants_survey.zip", "2406.07765v2.pdf"


def fig3_pairs(ours, shown):
    """The figure leaves out the numbers of small parts. Printed numbers go, in order,
    to our largest parts. Returns (pairs, parts without a printed number)."""
    keep = sorted(sorted(range(5), key=lambda i: -ours[i])[:len(shown)])
    return [(i, shown[keep.index(i)]) for i in keep], [i for i in range(5) if i not in keep]


def compare(head, body, pr, n=None, shift=0, levels=(4, 5)):
    """All comparisons. n, shift and levels exist only for the tests that must fail."""
    res = {"printed_n": int(pr["respondents"]), "without_entry": S.without_entry(head, body)}
    f4 = S.figure4(head, body, n)
    if len(f4) != 44 or len(pr["fig4"]) != 44:
        raise SystemExit("STOP: 44 bars expected, found %d in the data and %d in the paper" % (len(f4), len(pr["fig4"])))
    names = pr["fig4_labels"]
    if len(names) != 44:
        raise SystemExit("STOP: 44 labels expected in Figure 4, found %d" % len(names))
    for i, b in enumerate(f4):
        same = [j for j, c in enumerate(f4) if c["activity"] == b["activity"]]
        b["printed"] = pr["fig4"][(i + shift) % 44]
        b["ours"] = S.half_up(b["share"], 1)
        b["agrees"] = b["ours"] == Decimal(b["printed"])
        b["two_step"] = S.two_step(b["share"])
        # the label printed at this place must be the most alike of all labels of the activity
        like = {j: P.likeness(b["label"], names[(j + shift) % 44]) for j in same}
        b["own_label"] = max(like, key=like.get) == i
    res["fig4"] = f4
    pick = lambda lab: [b for b in f4 if b["label"].strip().lower() == lab]
    main = []
    for key, lab in (("main_tests", "generating tests"), ("main_code", "generating the new code")):
        b, = pick(lab)
        main.append((lab, b["ticked"], b["n"], b["ours"], Decimal(pr[key]), Decimal(b["printed"])))
    res["main"] = main
    f1 = S.figure1(head, body)
    flat = [v for row in pr["fig1"] for v in row]
    if len(f1) != 60 or len(flat) != 60:
        raise SystemExit("STOP: 60 cells expected in Figure 1")
    for c, v in zip(f1, flat):
        c["printed"], c["ours"], c["two_step"] = v, S.half_up(c["share"], 1), S.two_step(c["share"])
        c["agrees"] = c["ours"] == Decimal(v)
    res["fig1"] = f1
    k, share = S.any_tool(head, body, levels)
    res["any_tool"] = (k, S.half_up(share, 1), Decimal(pr["any_tool"]))
    f2 = S.figure2(head, body)
    res["fig2"] = [(q, i + 1, S.half_up(f2[q][i], 0), Decimal(row[i])) for q, row in zip(S.QUALITIES, pr["fig2"]) for i in range(5)]
    f3 = S.figure3(head, body)
    r3, hidden = [], []
    for s, _ in S.SCALES:
        for (a, _), shown in zip(S.ACTIVITIES, pr["fig3"][s]):
            pairs, left = fig3_pairs(f3[a, s], shown)
            r3 += [(a, s, i + 1, S.half_up(f3[a, s][i], 0), Decimal(v)) for i, v in pairs]
            hidden += [(a, s, i + 1, S.half_up(f3[a, s][i], 1)) for i in left]
    res["fig3"], res["fig3_hidden"] = r3, hidden
    t1 = S.table1(head, body)
    if len(pr["table1"]) != 10:
        raise SystemExit("STOP: ten correlations expected in Table 1")
    for t, v in zip(t1, pr["table1"]):
        t["printed"], t["agrees"] = v, "%.2f" % t["r"] == v or ("%.2f" % t["r"]).replace("-0.00", "0.00") == v
    res["table1"] = t1
    return res


def checks(res, head, body):
    """(name, ours, target, passed, part of the level or not)"""
    out = [("respondents in the file", len(body), res["printed_n"], len(body) == res["printed_n"], "main"),
           ("respondents with no entry at all in one of the five activities", res["without_entry"], 0, res["without_entry"] == 0, "main")]
    for lab, k, n, ours, text, bar in res["main"]:
        out.append(("Figure 4, %s, against the text (%d of %d)" % (lab, k, n), ours, text, ours == text, "main"))
        out.append(("Figure 4, %s, against the bar" % lab, ours, bar, ours == bar, "main"))
    f4 = res["fig4"]
    out.append(("Figure 4, bars that round to the printed value", sum(b["agrees"] for b in f4), 44, all(b["agrees"] for b in f4), "main"))
    for b in f4:
        if not b["agrees"]:
            out.append(("  bar %s %d (%d of %d = %.4f)" % (b["activity"], b["bar"], b["ticked"], b["n"], b["share"]), b["ours"], b["printed"], False, "main"))
    own = sum(b["own_label"] for b in f4)
    out.append(("Figure 4, bars whose printed label is the one in the file", own, 44, own == 44, "main"))
    k, o, t = res["any_tool"]
    out.append(("at least one tool in use (%d respondents)" % k, o, t, o == t, "other"))
    f1 = res["fig1"]
    out.append(("Figure 1, cells that round to the printed value", sum(c["agrees"] for c in f1), 60, all(c["agrees"] for c in f1), "other"))
    for c in f1:
        if not c["agrees"]:
            out.append(("  tool %d, level %d (%d answers = %.4f)" % (c["tool"], c["level"], c["count"], c["share"]), c["ours"], "not repeated here", False, "other"))
    for name, key in (("Figure 2", "fig2"), ("Figure 3", "fig3")):
        r = res[key]
        good = sum(x[-1] == x[-2] for x in r)
        out.append((name + ", parts that round to the printed value", good, len(r), good == len(r), "other"))
        out += [("  " + " ".join(map(str, x[:-2])), x[-2], "not repeated here", False, "other") for x in r if x[-1] != x[-2]]
    t1 = res["table1"]
    out.append(("Table 1, correlations equal at two decimals", sum(t["agrees"] for t in t1), 10, all(t["agrees"] for t in t1), "other"))
    return out


def main(inp, outdir):
    for f in (ZIP, PDF):
        if not os.path.isfile(os.path.join(inp, f)):
            raise SystemExit("STOP: input file missing: " + f + " (see inputs/SOURCES.tsv for its address)")
    os.makedirs(outdir, exist_ok=True)
    head, body = S.load(os.path.join(inp, ZIP))
    res = compare(head, body, P.read(os.path.join(inp, PDF)))
    ch = checks(res, head, body)

    def table(name, header, rows):
        with open(os.path.join(outdir, name), "w", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(header)
            w.writerows(rows)

    yes = lambda b: "yes" if b else "no"
    table("figure4.tsv", ["activity", "bar", "ticked", "respondents", "ours", "agrees with the figure"],
          [[b["activity"], b["bar"], b["ticked"], b["n"], b["ours"], yes(b["agrees"])] for b in res["fig4"]])
    table("figure1.tsv", ["tool", "level", "answers", "ours", "agrees with the figure"],
          [[c["tool"], c["level"], c["count"], c["ours"], yes(c["agrees"])] for c in res["fig1"]])
    table("figures2and3.tsv", ["figure", "item", "question", "point", "ours", "agrees with the figure"],
          [["2", q, "agree", i, o, yes(o == t)] for q, i, o, t in res["fig2"]] +
          [["3", a, s, i, o, yes(o == t)] for a, s, i, o, t in res["fig3"]] +
          [["3", a, s, i, o, "no number in the figure"] for a, s, i, o in res["fig3_hidden"]])
    table("table1.tsv", ["activity", "pair", "ours", "p_value", "agrees with the table"],
          [[t["activity"], t["pair"], "%.4f" % t["r"], "%.2g" % t["p"], yes(t["agrees"])] for t in res["table1"]])
    two4 = sum(b["two_step"] == Decimal(b["printed"]) for b in res["fig4"])
    two1 = sum(c["two_step"] == Decimal(c["printed"]) for c in res["fig1"])
    lines = ["%s\t%s\tours %s\ttarget %s\t%s" % ("PASSED" if ok else "FAILED", part, o, t, name) for name, o, t, ok, part in ch]
    lines.append("")
    lines.append("Diagnostic, not a check and not a match: if our shares are rounded first to two decimals and then to one, %d of 44 bars of Figure 4 and %d of 60 cells of Figure 1 agree. The paper does not say how it rounds." % (two4, two1))
    with open(os.path.join(outdir, "checks.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit("use: python3 code/run_all.py <inputs folder> [output folder]")
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    main(sys.argv[1], sys.argv[2] if len(sys.argv) == 3 else os.path.join(here, "out"))
