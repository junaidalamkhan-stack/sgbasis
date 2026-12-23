#!/usr/bin/env python3
"""Scripts for the experiments of the revised paper.

KIND       what is timed
comp       R: sagbi + SGBasis for the induced order (native ordering), composition with Theta
mixed      T: SGBasis on F o Theta, starting from the transported SAGBI basis H o Theta
direct     T: sagbi(G o Theta), then SGBasis; the phase is printed as soon as it ends
verify     cross-checks of comp against direct in T
compSGB / dirSGB   the same with SGB; the library directory decides which SGB is loaded
wcomp      comp through the monomial substitution LM(Theta) (induced order not dp, Dp, lp)
Times are CPU times (Singular `timer`) in milliseconds, resolution 10 ms."""
import json, sys
EX = []
for f in sys.argv[1:]: EX += json.load(open(f))
H = 'LIB "sgbasis.lib"; system("--ticks-per-sec",1000);\n'
def w(n, k, s): open(f"scripts/{n}_{k}.sing", "w").write(H + s + "quit;\n")
for e in EX:
    n = e['name']; sv = ",".join(e['svars']); th = ", ".join(e['theta'][v] for v in e['svars'])
    G = ", ".join(e['G']); F = ", ".join(e['F']); tv = e['tvars']; to = e['tord']; so = e['sord']
    src = f"ring r = 0,({sv}),{so};\nideal G = {G};\nideal F = {F};\n" if so else None
    tgt = f"ring tg = 0,({tv}),{to};\nideal Theta = {th};\n"
    if so:
        w(n, "comp", tgt + src + f'''int t0 = timer; ideal H = sagbi(G); int t1 = timer; ideal S = SGBasis(F,H); int t2 = timer;
setring tg; map phi = r, Theta; ideal HC = phi(H); ideal SC = phi(S); int t3 = timer;
"RESULT comp sagbi_ms", t1-t0, "sgb_ms", t2-t1, "compose_ms", t3-t2, "total_ms", t3-t0, "sizeH", size(HC), "sizeS", size(SC);
ideal LT = lead(Theta); map mu = r, LT; setring r; ideal LH = lead(H); ideal LS = lead(S); setring tg;
ideal MH = mu(LH); ideal MS = mu(LS); int i; int badLM;
for (i=1;i<=size(HC);i++) {{ if (leadmonom(HC[i]) != leadmonom(MH[i])) {{ badLM++; }} }}
for (i=1;i<=size(SC);i++) {{ if (leadmonom(SC[i]) != leadmonom(MS[i])) {{ badLM++; }} }}
"CHECK badLM", badLM;
write(":w res/{n}_lead.res", "ideal LHC = " + string(lead(HC)) + "; ideal LSC = " + string(lead(SC)) + ";");
setring r; write(":w res/{n}_src.res", "ideal H = " + string(H) + "; ideal S = " + string(S) + ";");
intvec c = sgCertify(G,F,H,S); "CERT", c;
''')
        w(n, "mixed", tgt + src + f'''execute(read("res/{n}_src.res"));
setring tg; map phi = r, Theta; int t0 = timer; ideal HC = phi(H); ideal FC = phi(F); int t1 = timer;
ideal ST = SGBasis(FC, HC); int t2 = timer;
"RESULT mixed compose_ms", t1-t0, "sgb_ms", t2-t1, "sizeS", size(ST);
execute(read("res/{n}_lead.res"));
"CHECK missing", sgMissing(LSC, ST, LHC), sgMissing(ST, LSC, LHC);
''')
        w(n, "verify", src.replace("ring r", "ring s") + f'''execute(read("res/{n}_src.res"));
ring r = 0,({tv}),{to}; ideal Theta = {th}; map phi = s, Theta; ideal HC = phi(H); ideal SC = phi(S); ideal FC = phi(F);
execute(read("res/{n}_direct.res"));
int i; int b1, b4, b5, b6, b7;
for (i=1;i<=size(HD);i++) {{ if (algebra_containment(leadmonom(HD[i]), lead(HC)) == 0) {{ b1++; }} }}
for (i=1;i<=size(HC);i++) {{ if (algebra_containment(leadmonom(HC[i]), lead(HD)) == 0) {{ b1++; }} }}
int b2 = sgCheck(SC, HD); int b3 = sgCheck(SD, HD); sgSetup(HD);
for (i=1;i<=size(SD);i++) {{ if (sgTopReduce(SD[i], SC, HD) != 0) {{ b4++; }} }}
for (i=1;i<=size(FC);i++) {{ if (sgTopReduce(FC[i], SC, HD) != 0) {{ b5++; }} }}
for (i=1;i<=size(SC);i++) {{ if (sgTopReduce(SC[i], SD, HD) != 0) {{ b6++; }} }}
b7 = sgMissing(SC, SD, HD) + sgMissing(SD, SC, HD) + (size(SC) != size(SD));
"VERIFY initalg", b1, "certSC", b2, "certSD", b3, "SDinSC", b4, "FCinSC", b5, "SCinSD", b6, "LMsets", b7;
''')
        w(n, "compSGB", f"ring R = 0,({sv}),dp;\nideal G = {G}; ideal F = {F};\nring T = 0,({tv}),{to};\nideal Theta = {th};\n" + f'''list L = SGcomp(R, "G", "F", Theta);
ideal S2 = L[2]; intvec tm = L[4];
"RESULT compSGB sagbi_ms", tm[1], "sgb_ms", tm[2], "compose_ms", tm[3], "total_ms", sum(tm), "sizeS", size(S2);
execute(read("res/{n}_lead.res"));
"CHECK missing", sgMissing(LSC, S2, LHC), "minimal", size(LSC);
''')
    else:
        w(n, "wcomp", f"ring R = 0,({sv}),dp;\nideal G = {G}; ideal F = {F};\nring T = 0,({tv}),{to};\nideal Theta = {th};\n" + f'''list D = sgInducedRing(Theta, R); "NATIVE", D[1]; "WE", string(D[3]);
list L = SGcomp(R, "G", "F", Theta, "SGBasis"); ideal HC = L[1]; ideal SC = L[2]; intvec tm = L[4];
"RESULT wcomp sagbi_ms", tm[1], "sgb_ms", tm[2], "compose_ms", tm[3], "total_ms", sum(tm), "sizeH", size(HC), "sizeS", size(SC);
write(":w res/{n}_src.res", "ideal H = " + L[5] + "; ideal S = " + L[6] + ";");
write(":w res/{n}_lead.res", "ideal LHC = " + string(lead(HC)) + "; ideal LSC = " + string(lead(SC)) + ";");
ideal M = lead(Theta); map mu = R, M; ideal GM = mu(G); ideal FM = mu(F);
setring R; execute(read("res/{n}_src.res")); setring T; ideal HM = mu(H); ideal SM = mu(S);
int badLM; int i; for (i=1;i<=size(HC);i++) {{ if (leadmonom(HC[i]) != leadmonom(HM[i])) {{ badLM++; }} }}
for (i=1;i<=size(SC);i++) {{ if (leadmonom(SC[i]) != leadmonom(SM[i])) {{ badLM++; }} }}
"CHECK badLM", badLM;
"CERT", sgCertify(GM,FM,HM,SM);
''')
        w(n, "mixed", f"ring s = 0,({sv}),dp;\nideal F = {F}; execute(read(\"res/{n}_src.res\"));\n" + tgt + f'''map phi = s, Theta; int t0 = timer; ideal HC = phi(H); ideal FC = phi(F); int t1 = timer;
ideal ST = SGBasis(FC, HC); int t2 = timer;
"RESULT mixed compose_ms", t1-t0, "sgb_ms", t2-t1, "sizeS", size(ST);
execute(read("res/{n}_lead.res"));
"CHECK missing", sgMissing(LSC, ST, LHC), sgMissing(ST, LSC, LHC);
''')
        w(n, "verify", f"ring s = 0,({sv}),dp;\nideal F = {F}; execute(read(\"res/{n}_src.res\"));\n" + f'''ring r = 0,({tv}),{to}; ideal Theta = {th}; map phi = s, Theta; ideal HC = phi(H); ideal SC = phi(S); ideal FC = phi(F);
execute(read("res/{n}_direct.res"));
int i; int b1, b4, b5, b6, b7;
for (i=1;i<=size(HD);i++) {{ if (algebra_containment(leadmonom(HD[i]), lead(HC)) == 0) {{ b1++; }} }}
for (i=1;i<=size(HC);i++) {{ if (algebra_containment(leadmonom(HC[i]), lead(HD)) == 0) {{ b1++; }} }}
int b2 = sgCheck(SC, HD); int b3 = sgCheck(SD, HD); sgSetup(HD);
for (i=1;i<=size(SD);i++) {{ if (sgTopReduce(SD[i], SC, HD) != 0) {{ b4++; }} }}
for (i=1;i<=size(FC);i++) {{ if (sgTopReduce(FC[i], SC, HD) != 0) {{ b5++; }} }}
for (i=1;i<=size(SC);i++) {{ if (sgTopReduce(SC[i], SD, HD) != 0) {{ b6++; }} }}
b7 = sgMissing(SC, SD, HD) + sgMissing(SD, SC, HD) + (size(SC) != size(SD));
"VERIFY initalg", b1, "certSC", b2, "certSD", b3, "SDinSC", b4, "FCinSC", b5, "SCinSD", b6, "LMsets", b7;
''')
    pre = f"ring s = 0,({sv}),dp;\nideal G = {G}; ideal F = {F};\nring r = 0,({tv}),{to};\nideal Theta = {th};\nmap phi = s, Theta; int t0 = timer; ideal GC = phi(G); ideal FC = phi(F); int t1 = timer;\n"
    w(n, "direct", pre + f'''ideal HD = sagbi(GC); int t2 = timer; "PHASE sagbi_ms", t2-t1, "sizeH", size(HD);
ideal SD = SGBasis(FC,HD); int t3 = timer;
"RESULT direct compose_ms", t1-t0, "sagbi_ms", t2-t1, "sgb_ms", t3-t2, "total_ms", t3-t0, "sizeH", size(HD), "sizeS", size(SD);
write(":w res/{n}_direct.res", "ideal HD = " + string(HD) + "; ideal SD = " + string(SD) + ";");
''')
    if so:
        w(n, "dirSGB", pre + f'''ideal HD = sagbi(GC); int t2 = timer; "PHASE sagbi_ms", t2-t1;
ideal SD = SGB(FC,HD); int t3 = timer;
"RESULT dirSGB compose_ms", t1-t0, "sagbi_ms", t2-t1, "sgb_ms", t3-t2, "total_ms", t3-t0, "sizeS", size(SD);
execute(read("res/{n}_lead.res"));
"CHECK missing", sgMissing(LSC, SD, HD), "minimal", size(LSC);
''')
print(len(EX), "examples")
