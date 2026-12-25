"""python3 test/must_fail.py <inputs folder>: each change must make a named check fail."""
import os, subprocess, sys, tempfile
sys.dont_write_bytecode = True
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(root, "code"))
import run_all as R

inp = sys.argv[1]
head, body = R.S.load(os.path.join(inp, R.ZIP))
pr = R.P.read(os.path.join(inp, R.PDF))


def failed(rows=body, **kw):
    return {c[0].split(" (")[0].strip(): not c[3] for c in R.checks(R.compare(head, rows, pr, **kw), head, rows)}


mains = ["Figure 4, generating tests, against the text", "Figure 4, generating the new code, against the text"]
base = failed()
ok = [("T0 unchanged: both main numbers pass", not any(base[m] for m in mains))]
f = failed(n=547)
ok.append(("T1 denominator 547: both main numbers fail", all(f[m] for m in mains)))
f = failed(shift=1)
ok.append(("T2 bars paired with the next one: both main bars and the check of the labels fail",
           all(f[m.replace("text", "bar")] for m in mains) and f["Figure 4, bars whose printed label is the one in the file"]))
f = failed(rows=body[24:])
ok.append(("T3 first 24 respondents dropped: the count of respondents and a main number fail",
           f["respondents in the file"] and any(f[m] for m in mains)))
f = failed(levels=(5,))
ok.append(("T4 regular use only: the share with a tool in use fails", f["at least one tool in use"]))
gap = [list(r) for r in body]
for _, _, _, j in R.S.stage_columns(head)[:9]:
    gap[0][j] = ""
f = failed(rows=gap)
ok.append(("T6 one respondent with every box of an activity empty: the check of empty answers fails",
           f["respondents with no entry at all in one of the five activities"] and not base["respondents with no entry at all in one of the five activities"]))
with tempfile.TemporaryDirectory() as d:
    p = subprocess.run([sys.executable, os.path.join(root, "code", "run_all.py"), d, os.path.join(d, "o")], capture_output=True, text=True)
ok.append(("T5 no inputs: the program stops with a message", p.returncode != 0 and "STOP: input file missing" in p.stderr))
for name, good in ok:
    print("as expected" if good else "NOT AS EXPECTED", name, sep="\t")
sys.exit(not all(g for _, g in ok))
