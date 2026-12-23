#!/usr/bin/env python3
"""Collect the logs into tables (LaTeX) and CSV files.
usage: maketables.py ARCHIVE OUTDIR   (ARCHIVE: folder with results_sgb.csv and results_sgbfix.csv
of the first series, used only for the runs that did not finish there)"""
import re, os, csv, sys
ARC, OUT = sys.argv[1], sys.argv[2]
LIM = 900
def log(d, n, k):
    f = f"{d}/{n}_{k}.log"; return open(f).read() if os.path.exists(f) else None
def kv(txt, key):
    m = re.search(rf"^{key} (.*)$", txt or "", re.M)
    if not m: return None
    t = m.group(1).split(); return {t[i]: int(t[i+1]) for i in range(0, len(t) - 1, 2)}
def status(txt):
    """finished / limit / mem / other, from the exit line and the Singular message"""
    if txt is None: return "?"
    ex = re.findall(r"^EXIT (\d+)", txt, re.M)[-1]
    if re.search("no more memory|out of memory|unable to allocate memory", txt, re.I): return "mem"
    if ex == "0" and re.search("^RESULT", txt, re.M): return "ok"
    cpu = re.search(r"CPU_s ([\d.]+)", txt)
    sy = re.search(r"SYS_s ([\d.]+)", txt)   # user time only in the older logs; the limit counts user + system time
    if ex in ("137", "152") and cpu and float(cpu.group(1)) + (float(sy.group(1)) if sy else 0.05 * LIM) >= LIM - 5: return "limit"
    return "exit" + ex
def s(ms): return f"{ms/1000:.2f}"
def ratio(a, b):
    if a is None or b is None or a < 100 or b < 100: return "--"
    r = a / b; return f"{r:.0f}" if r >= 10 else f"{r:.1f}"
MARK = {"limit": rf"$>{LIM}$", "mem": "mem", "ok": "", "?": "??"}
def lab(n): t, g = re.match(r"K(\d+)G(\d)", n).groups(); return f"$\\Theta_{{{t}}}$, $G_{g}$"
SM = [f"K{t}G{g}" for t in range(2, 9) for g in range(2, 7)]
WE = [f"K{t}G{g}" for t in (9, 10, 11) for g in range(2, 7)]

def table3(names, kind, label, caption, csvname):
    rows = []; out = [r"\begin{table}[htbp]", r"\centering\scriptsize\setlength{\tabcolsep}{3.2pt}", rf"\caption{{{caption}}}", rf"\label{{{label}}}",
        r"\begin{tabular}{@{}lrrrrrrrrrrrrrr@{}}", r"\toprule",
        r" & & & \multicolumn{4}{c}{comp} & \multicolumn{3}{c}{mixed} & \multicolumn{3}{c}{direct} & \multicolumn{2}{c}{ratio}\\",
        r"\cmidrule(lr){4-7}\cmidrule(lr){8-10}\cmidrule(lr){11-13}\cmidrule(l){14-15}",
        r"$\Theta$, $G$ & $|H|$ & $|S|$ & SAGBI & SG & comp.\ & total & comp.\ & SG & total & SAGBI & SG & total & d/m & m/c\\", r"\midrule"]
    prev = None
    for n in names:
        if prev and n.split("G")[0] != prev: out.append(r"\addlinespace")
        prev = n.split("G")[0]
        C = kv(log("logs", n, kind), "RESULT " + kind); mt = log("logs", n, "mixed"); M = kv(mt, "RESULT mixed")
        dt = log("logs", n, "direct"); D = kv(dt, "RESULT direct"); P = kv(dt, "PHASE")
        ct = C["total_ms"]; mm = C["sagbi_ms"] + M["compose_ms"] + M["sgb_ms"] if M else None; dd = D["total_ms"] if D else None
        l = lab(n) + (r"$^\ast$" if D and D["sizeH"] != C["sizeH"] else "")
        row = [l, C["sizeH"], C["sizeS"], s(C["sagbi_ms"]), s(C["sgb_ms"]), s(C["compose_ms"]), s(ct)]
        row += [s(M["compose_ms"]), s(M["sgb_ms"]), s(mm)] if M else ["--", "--", MARK.get(status(mt), status(mt))]
        row += [s(D["sagbi_ms"]), s(D["sgb_ms"]), s(dd)] if D else [s(P["sagbi_ms"]) if P else "--", "--", MARK.get(status(dt), status(dt))]
        row += [ratio(dd, mm), ratio(mm, ct)]
        out.append(" & ".join(map(str, row)) + r"\\")
        rows.append([n] + row[1:7] + row[7:10] + row[10:13] + row[13:] + [status(dt), (re.search(r"MAXRSS_KB (\d+)", dt or "") or [0, ""])[1], D["sizeH"] if D else (P["sizeH"] if P else "")])
    out += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
    open(f"{OUT}/{label.replace('tab:', 'table_')}.tex", "w").write("\n".join(out) + "\n")
    w = csv.writer(open(csvname, "w", newline="")); w.writerow("example H S comp_sagbi comp_sg comp_compose comp_total mixed_compose mixed_sg mixed_total direct_sagbi direct_sg direct_total ratio_direct_mixed ratio_mixed_comp direct_status direct_maxrss_kb H_direct".split()); w.writerows(rows)
    return rows

def tableSGB(d, arc, label, caption, csvname, showratio):
    A = {r["example"]: r for r in csv.DictReader(open(f"{ARC}/{arc}"))}; rows = []
    out = [r"\begin{table}[htbp]", r"\centering\footnotesize\setlength{\tabcolsep}{4pt}", rf"\caption{{{caption}}}", rf"\label{{{label}}}",
        r"\begin{tabular}{@{}lrrrrrrrrrr" + ("r" if showratio else "") + "@{}}", r"\toprule", r" & \multicolumn{6}{c}{comp} & \multicolumn{4}{c}{direct}" + (" &" if showratio else "") + r"\\",
        r"\cmidrule(lr){2-7}\cmidrule(lr){8-11}",
        r"$\Theta$, $G$ & $|S|$ & SAGBI & SGB & comp.\ & total & miss & SAGBI & SGB & total & miss" + (" & ratio" if showratio else "") + r"\\", r"\midrule"]
    prev = None
    for n in SM:
        if prev and n[:2] != prev: out.append(r"\addlinespace")
        prev = n[:2]
        ct = log(d, n, "compSGB"); C = kv(ct, "RESULT compSGB"); mc = kv(ct, "CHECK"); dt = log(d, n, "dirSGB"); D = kv(dt, "RESULT dirSGB"); md = kv(dt, "CHECK")
        row = [lab(n)]
        if C: row += [C["sizeS"], s(C["sagbi_ms"]), s(C["sgb_ms"]), s(C["compose_ms"]), s(C["total_ms"]), mc["missing"]]
        else: row += ["--", "--", "--", "--", MARK.get(status(ct), "?") if ct else "limit", "--"]
        if D: row += [s(D["sagbi_ms"]), s(D["sgb_ms"]), s(D["total_ms"]), md["missing"]]
        elif dt: row += ["--", "--", MARK.get(status(dt), status(dt)), "--"]
        else: row += ["--", "--", "n.r." if A[n]["direct_total_s"].startswith("n.r") else "limit", "--"]
        row += [ratio(D["total_ms"], C["total_ms"]) if C and D and mc["missing"] == 0 and md["missing"] == 0 else "--"]
        out.append(" & ".join(map(str, row if showratio else row[:-1])) + r"\\"); rows.append([n] + row[1:])
    out += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
    open(f"{OUT}/{label.replace('tab:', 'table_')}.tex", "w").write("\n".join(out) + "\n")
    w = csv.writer(open(csvname, "w", newline="")); w.writerow("example S comp_sagbi comp_sgb comp_compose comp_total comp_miss direct_sagbi direct_sgb direct_total direct_miss ratio".split()); w.writerows(rows)
    return rows

CAP3 = (r"SG-bases computed with \texttt{SGBasis}, CPU times in seconds. \emph{comp}: $H$ and $S$ computed in $R$, both composed. \emph{mixed}: $H$ computed in $R$ "
        r"(time as in the comp column), $H$ and $F$ composed, SG-basis computed in $T$. \emph{direct}: everything computed in $T$ from $G\circ\Theta$ and $F\circ\Theta$. $|H|$, $|S|$: sizes for the comp method. "
        rf"$>{LIM}$: CPU limit reached; mem: limit of 4.4\,GB of memory reached. Ratios d/m (direct by mixed: effect of part~(b)) and m/c (mixed by comp: effect of part~(c)) are given only when both totals are at least 0.1\,s. ")
if __name__ == "__main__":
    table3(SM, "comp", "tab:times", CAP3 + r"$^\ast$: \texttt{sagbi} returned $38$ elements in $T$.", "results.csv")
    table3(WE, "wcomp", "tab:weighted", r"Induced orders that are not \texttt{dp}, \texttt{Dp} or \texttt{lp} on permuted variables. Columns as in Table~\ref{tab:times}; the comp method and the SAGBI step of the mixed method use the monomial substitution of Proposition~\ref{prop:monomial}, and the time for recovering $H$ and $S$ is part of the composition time.", "results_weighted.csv")
    cap = (r"CPU times in seconds. $|S|$: size of the output in $R$. miss: number of minimal generators of $\LM(J)$ that the output does not reach; the output is an SG-basis if and only if miss $=0$. "
           r"limit: stopped after $580$\,s of elapsed time in the first series of runs. n.r.: not run (see text).")
    tableSGB("logs_sgb", "results_sgb.csv", "tab:sgb", r"\texttt{SGB} of the distributed library \texttt{sagbigrob.lib}~\cite{sagbigrob}. " + cap.replace("n.r.: not", r"mem: limit of 4.4\,GB of memory reached. n.r.: not"), "results_sgb.csv", False)
    tableSGB("logs_sgbfix", "results_sgbfix.csv", "tab:sgbfix", r"\texttt{SGB} of the corrected library \texttt{sagbigrob\_fixed.lib}. Columns as in Table~\ref{tab:sgb}. The ratio (direct by comp) is given only when both outputs are SG-bases and both totals are at least 0.1\,s.", "results_sgbfix.csv", True)
