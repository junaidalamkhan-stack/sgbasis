#!/usr/bin/env python3
"""Table 2 of the paper: SG-bases with SGB (sagbigrob.lib), comp vs direct."""
import re, glob, csv, os, sys
TO = 580
LOG = sys.argv[1] if len(sys.argv) > 1 else "logs6"
TAG = sys.argv[2] if len(sys.argv) > 2 else "sgb"
def get(path, key):
    if not os.path.exists(path): return None, None, None
    t = open(path).read()
    m = re.search(r'RESULT \w+ (.*)', t); m2 = re.search(r'RESULT2 \w+ missing (\d+)', t)
    ex = re.findall(r'EXIT (\d+)', t)
    d = None
    if m:
        tok = m.group(1).split(); d = {}
        for i in range(0, len(tok) - 1, 2):
            try: d[tok[i]] = int(tok[i+1])
            except ValueError: pass
    return d, (int(m2.group(1)) if m2 else None), (ex[-1] if ex else None)
names = sorted({os.path.basename(f)[:4] for f in glob.glob('logs4/K*_comp.log')}, key=lambda s: (int(s[1]), int(s[3])))
def secs(ms): return f"{ms/1000:.2f}"
def fail(code): return 'mem' if code == '137' else f'$>{TO}$'
rows = []; out = []
for n in names:
    c, cm, ce = get(f'{LOG}/{n}_compSGB.log', 'compSGB')
    d, dm, de = get(f'{LOG}/{n}_dirSGB.log', 'dirSGB')
    dd = open(f'logs4/{n}_direct.log').read()
    sag_ok = 'RESULT' in dd
    # sgbasis.lib (certified) totals, for reference
    cc = re.search(r'total_ms (\d+)', open(f'logs4/{n}_comp.log').read())
    lab = f'$\\Theta_{n[1]}$, $G_{n[3]}$'
    if c: ctime = secs(c['total_ms']); csz = str(c['sizeS'])
    else: ctime = fail(ce); csz = '--'
    if not sag_ok:
        dsag, dsgb, dtot = '--', '--', r'n.r.'
    elif d:
        dsag, dsgb, dtot = secs(d['sagbi_ms']), secs(d['sgb_ms']), secs(d['total_ms'])
    else:
        dsag, dsgb, dtot = '--', '--', fail(de)
    miss = cm if cm is not None else dm
    missS = str(miss) if miss is not None else '--'
    if cm is not None and dm is not None and cm != dm: missS = f'{cm}/{dm}'
    ratio = '--'
    if c and d:
        ratio = f"{d['total_ms']/max(c['total_ms'],10):.1f}" if d['total_ms'] < 10*max(c['total_ms'],10) else f"{d['total_ms']/max(c['total_ms'],10):.0f}"
        if d['total_ms'] < 10 and c['total_ms'] < 10: ratio = '--'
    rows.append([n, csz, ctime, dsag, dsgb, dtot, ratio, missS])
lines = [r'\begin{table}[htbp]', r'\centering\small',
 r'\caption{SG-bases computed with \texttt{SGB} of \texttt{sagbigrob.lib}~\cite{sagbigrob}. CPU times in seconds. '
 r'\emph{comp}: \texttt{SGcomp} (induced order, \texttt{sagbi} and \texttt{SGB} in $R$, composition). '
 r'\emph{direct}: \texttt{sagbi} and \texttt{SGB} on the composed generators in $T$. $|S|$: size of the output of \texttt{SGB} in $R$. '
 r'miss: number of minimal generators of $\LM(J)$ not reached by the output (0: the output is an SG-basis); $a/b$: $a$ for the comp output, which is the same in $R$ and in $T$, and $b$ for the direct output. '
 r'$>' + str(TO) + r'$: CPU time limit; mem: out of memory; n.r.: not run, because \texttt{sagbi} on the composed generators did not finish (Table~\ref{tab:times}).}',
 r'\label{tab:' + TAG + '}', r'\begin{tabular}{@{}lrrrrrrc@{}}', r'\toprule',
 r' & \multicolumn{2}{c}{comp} & \multicolumn{3}{c}{direct} & & \\', r'\cmidrule(lr){2-3}\cmidrule(lr){4-6}',
 r'$\Theta$, $G$ & $|S|$ & total & SAGBI & SGB & total & ratio & miss\\', r'\midrule']
prev = None
for r in rows:
    if prev and r[0][1] != prev: lines.append(r'\addlinespace')
    prev = r[0][1]
    lines.append(' & '.join([f'$\\Theta_{r[0][1]}$, $G_{r[0][3]}$'] + r[1:]) + r'\\')
lines += [r'\bottomrule', r'\end{tabular}', r'\end{table}']
open(f'table_{TAG}.tex', 'w').write('\n'.join(lines) + '\n')
with open(f'results_{TAG}.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['example', 'S_size_comp', 'comp_total_s', 'direct_sagbi_s', 'direct_sgb_s', 'direct_total_s', 'ratio', 'missing'])
    w.writerows(rows)
for r in rows: print(r)
