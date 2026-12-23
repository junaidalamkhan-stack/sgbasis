#!/usr/bin/env python3
"""Generate Singular scripts for the induced-order composition experiments.

For each example of examples2.json:
  <name>_order.sing   prints W*E (target order matrix times exponent matrix) and
                      the order matrix of the native source ordering
  <name>_comp.sing    sagbi + SGB in the source ring (induced order), then compose
  <name>_direct.sing  compose the generators, then sagbi + SGB in the target ring
  <name>_verify.sing  cross-checks the two answers in the target ring
Times are CPU times (Singular `timer`) in milliseconds.
"""
import json, sys

EX = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'examples2.json'))
HDR = ('LIB "sgbasis.lib"; LIB "sgcomp.lib"; system("--ticks-per-sec",1000);\n')


def common(e):
    sv = e['svars']
    th_s = ", ".join(e['theta'][v] for v in sv)          # images in source var order
    return sv, th_s


def order(e):
    sv, th_s = common(e)
    return HDR + f'''
ring tg = 0,({e['tvars']}),{e['tord']};
ideal Theta = {th_s};
intmat W = ordMatrix(); intmat E = expMatrix(Theta); intmat WE = W*E;
"ROWS_WE", nrows(WE); "WE", WE;
"LMTHETA", lead(Theta);
ring r = 0,({",".join(sv)}),{e['sord']};
intmat Ws = ordMatrix();
"ROWS_WS", nrows(Ws); "WS", Ws;
quit;
'''


def comp(e):
    sv, th_s = common(e)
    return HDR + f'''
ring tg = 0,({e['tvars']}),{e['tord']};
ideal Theta = {th_s};
ideal LT = lead(Theta);
ring r = 0,({",".join(sv)}),{e['sord']};
ideal G = {", ".join(e['G'])};
ideal F = {", ".join(e['F'])};
int t0 = timer;
ideal H = sagbi(G);
int t1 = timer;
ideal S = SGBasis(F,H);
int t2 = timer;
ideal LH = lead(H); ideal LS = lead(S); int nH = size(H); int nS = size(S);
setring tg;
map phi = r, Theta;
ideal HC = phi(H); ideal SC = phi(S);
int t3 = timer;
map mu = r, LT;
ideal MH = mu(LH); ideal MS = mu(LS);
// leading-monomial identity LM(h o Theta) = LM(h) o LM(Theta)
int i; int badLM;
for (i=1;i<=nH;i++) {{ if (leadmonom(HC[i]) != leadmonom(MH[i])) {{ badLM++; }} }}
for (i=1;i<=nS;i++) {{ if (leadmonom(SC[i]) != leadmonom(MS[i])) {{ badLM++; }} }}
"RESULT comp sagbi_ms", t1-t0, "sgb_ms", t2-t1, "compose_ms", t3-t2, "total_ms", t3-t0, "sizeH", nH, "sizeS", nS, "badLM", badLM;
write(":w {e['name']}_comp.res", "ideal HC = " + string(HC) + ";");
write(":a {e['name']}_comp.res", "ideal SC = " + string(SC) + ";");
quit;
'''


def direct(e):
    sv, th_s = common(e)
    return HDR + f'''
ring s = 0,({",".join(sv)}),dp;
ideal G = {", ".join(e['G'])};
ideal F = {", ".join(e['F'])};
ring r = 0,({e['tvars']}),{e['tord']};
ideal Theta = {th_s};
map phi = s, Theta;
int t0 = timer;
ideal GC = phi(G); ideal FC = phi(F);
int t1 = timer;
ideal HD = sagbi(GC);
int t2 = timer;
ideal SD = SGBasis(FC,HD);
int t3 = timer;
"RESULT direct compose_ms", t1-t0, "sagbi_ms", t2-t1, "sgb_ms", t3-t2, "total_ms", t3-t0, "sizeH", size(HD), "sizeS", size(SD);
write(":w {e['name']}_direct.res", "ideal HD = " + string(HD) + ";");
write(":a {e['name']}_direct.res", "ideal SD = " + string(SD) + ";");
quit;
'''


def verify(e):
    sv, th_s = common(e)
    return HDR + f'''
ring s = 0,({",".join(sv)}),dp;
ideal F = {", ".join(e['F'])};
ring r = 0,({e['tvars']}),{e['tord']};
ideal Theta = {th_s};
map phi = s, Theta; ideal FC = phi(F);
execute(read("{e['name']}_comp.res")); execute(read("{e['name']}_direct.res"));
int i; int b1, b2, b3, b4, b5, b6, b7;
// (1) the two SAGBI bases have the same initial algebra
for (i=1;i<=size(HD);i++) {{ if (algebra_containment(leadmonom(HD[i]), lead(HC)) == 0) {{ b1++; }} }}
for (i=1;i<=size(HC);i++) {{ if (algebra_containment(leadmonom(HC[i]), lead(HD)) == 0) {{ b1++; }} }}
// (2) SG-basis certificates: all S-polynomials top-reduce to zero
b2 = sgCheck(SC, HD);
b3 = sgCheck(SD, HD);
// (3) the same ideal of B: SD, FC reduce to zero by SC, and SC by SD
sgSetup(HD);
for (i=1;i<=size(SD);i++) {{ if (sgTopReduce(SD[i], SC, HD) != 0) {{ b4++; }} }}
for (i=1;i<=size(FC);i++) {{ if (sgTopReduce(FC[i], SC, HD) != 0) {{ b5++; }} }}
for (i=1;i<=size(SC);i++) {{ if (sgTopReduce(SC[i], SD, HD) != 0) {{ b6++; }} }}
// (4) the minimal SG-bases have the same leading monomials
ideal L1, L2;
for (i=1;i<=size(SC);i++) {{ L1[i] = leadmonom(SC[i]); }}
for (i=1;i<=size(SD);i++) {{ L2[i] = leadmonom(SD[i]); }}
L1 = sort(L1)[1]; L2 = sort(L2)[1];
if (size(L1) != size(L2)) {{ b7 = 1; }} else {{ for (i=1;i<=size(L1);i++) {{ if (L1[i] != L2[i]) {{ b7++; }} }} }}
"VERIFY initalg", b1, "certSC", b2, "certSD", b3, "SDinSC", b4, "FCinSC", b5, "SCinSD", b6, "LMsets", b7;
quit;
'''


for e in EX:
    for k, f in [('order', order), ('comp', comp), ('direct', direct), ('verify', verify)]:
        open(f"{e['name']}_{k}.sing", "w").write(f(e))
print("generated", [e['name'] for e in EX])
