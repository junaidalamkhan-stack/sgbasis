#!/usr/bin/env python3
"""Collect RESULT/VERIFY lines from logs4/ and write the LaTeX table and a CSV."""
import re, glob, csv, sys
TO = int(sys.argv[1]) if len(sys.argv) > 1 else 900
rows = []
def kv(line):
    t = line.split(); d = {}
    for i in range(2, len(t) - 1, 2): d[t[i]] = int(t[i+1])
    return d
names = sorted({re.sub(r'_(comp|direct|verify)\.log$', '', f.split('/')[-1]) for f in glob.glob('logs4/K*_comp.log')},
               key=lambda s: (int(s[1]), int(s[3])))
for n in names:
    c = open(f'logs4/{n}_comp.log').read(); dl = f'logs4/{n}_direct.log'
    d = open(dl).read() if glob.glob(dl) else ''
    v = open(f'logs4/{n}_verify.log').read() if glob.glob(f'logs4/{n}_verify.log') else ''
    rc = [l for l in c.splitlines() if l.startswith('RESULT comp')]
    rd = [l for l in d.splitlines() if l.startswith('RESULT direct')]
    rv = [l for l in v.splitlines() if l.startswith('VERIFY')]
    C = kv(rc[0]) if rc else None; D = kv(rd[0]) if rd else None
    ver = None
    if rv:
        nums = [int(x) for x in re.findall(r'-?\d+', rv[0])]; ver = all(x == 0 for x in nums) and C['badLM'] == 0
    rows.append(dict(name=n, C=C, D=D, ver=ver, dexit=re.findall(r'EXIT (\d+)', d)))
def s(ms): return f"{ms/1000:.2f}"
with open('results.csv', 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['example', 'H', 'S', 'comp_sagbi_s', 'comp_sg_s', 'comp_compose_s', 'comp_total_s',
                'direct_compose_s', 'direct_sagbi_s', 'direct_sg_s', 'direct_total_s', 'H_direct', 'S_direct', 'verified'])
    for r in rows:
        C, D = r['C'], r['D']
        w.writerow([r['name'], C['sizeH'], C['sizeS'], s(C['sagbi_ms']), s(C['sgb_ms']), s(C['compose_ms']), s(C['total_ms'])] +
                   ([s(D['compose_ms']), s(D['sagbi_ms']), s(D['sgb_ms']), s(D['total_ms']), D['sizeH'], D['sizeS']] if D else ['', '', '', f'>{TO}', '', '']) +
                   [r['ver']])
out = [r'\begin{table}[htbp]', r'\centering\small',
       r'\caption{CPU times in seconds. SG-bases computed with the certified completion \texttt{SGBasis}. \emph{comp}: SAGBI basis and SG-basis in $R$ for the induced order, then composition with $\Theta$. '
       r'\emph{direct}: SAGBI basis and SG-basis of the composed generators in $T$. $|H|$, $|S|$: sizes of the computed SAGBI basis and minimal SG-basis '
       r'of the comp method. Direct runs that did not finish are marked $>' + str(TO) + r'$ (CPU time limit) or mem (killed for lack of memory). Timer resolution is 10\,ms; ratios use 0.01\,s for comp totals below that. $^\ast$: the two SAGBI bases returned have different sizes (\texttt{sagbi} does not minimise), with the same initial algebra.}',
       r'\label{tab:times}',
       r'\begin{tabular}{@{}lrrrrrrrrrr@{}}', r'\toprule',
       r' & & & \multicolumn{4}{c}{comp} & \multicolumn{3}{c}{direct} & \\',
       r'\cmidrule(lr){4-7}\cmidrule(lr){8-10}',
       r'$\Theta$, $G$ & $|H|$ & $|S|$ & SAGBI & SG & comp.\ & total & SAGBI & SG & total & ratio\\', r'\midrule']
prev = None
for r in rows:
    C, D = r['C'], r['D']; t = int(r['name'][1]); g = int(r['name'][3])
    if prev is not None and t != prev: out.append(r'\addlinespace')
    prev = t
    lab = f'$\\Theta_{t}$, $G_{g}$'
    comp = [s(C['sagbi_ms']), s(C['sgb_ms']), s(C['compose_ms']), s(C['total_ms'])]
    if D:
        tot = max(C['total_ms'], 10)
        ratio = f"{D['total_ms']/tot:.0f}" if D['total_ms'] >= 10 * tot else f"{D['total_ms']/tot:.1f}"
        if D['total_ms'] < 10 and C['total_ms'] < 10: ratio = '--'
        dir_ = [s(D['sagbi_ms']), s(D['sgb_ms']), s(D['total_ms']), ratio]
        if D['sizeH'] != C['sizeH'] or D['sizeS'] != C['sizeS']: lab += r'$^\ast$'
    else:
        code = r['dexit'][-1] if r['dexit'] else '?'
        mark = 'mem' if code == '137' else f'$>{TO}$'
        dir_ = ['--', '--', mark, '--']
    out.append(' & '.join([lab, str(C['sizeH']), str(C['sizeS'])] + comp + dir_) + r'\\')
out += [r'\bottomrule', r'\end{tabular}', r'\end{table}']
open('table_induced.tex', 'w').write('\n'.join(out) + '\n')
for r in rows: print(r['name'], r['C']['total_ms'] if r['C'] else None, r['D']['total_ms'] if r['D'] else 'TO', r['ver'], r['dexit'])
