#!/usr/bin/env python3
"""Scripts for the comparison with sagbigrob.lib (SGB):
  <ex>_sgcomp.sing  : SGcomp (induced order found automatically, compute in R, compose)
  <ex>_srcSGB.sing  : sagbi + SGB in R with the induced order, then compose; completeness check
  <ex>_dirSGB.sing  : sagbi + SGB on the composed generators in T; completeness check
Completeness: 'missing' = number of elements of the certified minimal SG-basis whose
leading monomial is not divisible (in the initial algebra) by a leading monomial of
the SGB output; 'failing' = S-polynomials of the SGB output that do not reduce to 0."""
import json, sys
EX = []
for f in sys.argv[1:]: EX += json.load(open(f))
H = 'LIB "sgbasis.lib"; LIB "sagbigrob.lib"; system("--ticks-per-sec",1000);\n'
for e in EX:
    sv = e['svars']; th = ", ".join(e['theta'][v] for v in sv); n = e['name']
    G = ", ".join(e['G']); F = ", ".join(e['F'])
    open(f"{n}_sgcomp.sing", "w").write(H + f'''
ring R = 0,({",".join(sv)}),dp;
ideal G = {G}; ideal F = {F};
ring T = 0,({e['tvars']}),{e['tord']};
ideal Theta = {th};
int t0 = timer;
list L = SGcomp(R, "G", "F", Theta);
int t1 = timer;
ideal H2 = L[1]; ideal S2 = L[2];
execute(read("{n}_comp.res"));
int m1 = sgMissing(SC, S2, HC); int m2 = sgMissing(S2, SC, HC);
"RESULT sgcomp total_ms", t1-t0, "sizeH", size(H2), "sizeS", size(S2), "agree", m1+m2, L[3];
quit;
''')
    open(f"{n}_srcSGB.sing", "w").write(H + f'''
ring tg = 0,({e['tvars']}),{e['tord']};
ideal Theta = {th};
ring r = 0,({",".join(sv)}),{e['sord']};
ideal G = {G}; ideal F = {F};
int t0 = timer;
ideal H = sagbi(G);
int t1 = timer;
ideal S = SGB(F, H);
int t2 = timer;
setring tg; map phi = r, Theta; ideal SC = phi(S); int t3 = timer;
setring r;
ideal Strue = SGBasis(F, H);
int miss = sgMissing(Strue, S, H); int fail = sgCheck(simplify(S, 2), H);
"RESULT srcSGB sagbi_ms", t1-t0, "sgb_ms", t2-t1, "compose_ms", t3-t2, "total_ms", t3-t0, "sizeS", size(S), "missing", miss, "failing", fail;
quit;
''')
    open(f"{n}_dirSGB.sing", "w").write(H + f'''
ring s = 0,({",".join(sv)}),dp;
ideal G = {G}; ideal F = {F};
ring r = 0,({e['tvars']}),{e['tord']};
ideal Theta = {th};
map phi = s, Theta;
int t0 = timer;
ideal GC = phi(G); ideal FC = phi(F);
ideal HD = sagbi(GC);
int t1 = timer;
ideal SD = SGB(FC, HD);
int t2 = timer;
"RESULT dirSGB sagbi_ms", t1-t0, "sgb_ms", t2-t1, "total_ms", t2-t0, "sizeS", size(SD);
execute(read("{n}_comp.res"));
int miss = sgMissing(SC, SD, HD);
"RESULT2 dirSGB missing", miss;
quit;
''')
print(len(EX))
