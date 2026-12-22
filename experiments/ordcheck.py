#!/usr/bin/env python3
"""Check that the native source ordering equals the induced order W*E.
Two nonsingular n x n order matrices A, B define the same monomial order iff
B = L*A with L lower triangular with positive diagonal.  Rows of W*E that are
linear combinations of earlier rows are redundant and are dropped first."""
import sys, re, subprocess
from fractions import Fraction as Fr

def parse(out, tag, ncols):
    m = re.search(rf'ROWS_{tag} (\d+) {tag} ([-\d,\s]+?)(?:LMTHETA|ROWS_|$)', out, re.S)
    rows = int(m.group(1)); nums = [int(t) for t in re.findall(r'-?\d+', m.group(2))]
    return [nums[i*ncols:(i+1)*ncols] for i in range(rows)]

def rank(M):
    M = [[Fr(x) for x in r] for r in M]; rk = 0; cols = len(M[0]) if M else 0
    for c in range(cols):
        p = next((i for i in range(rk, len(M)) if M[i][c] != 0), None)
        if p is None: continue
        M[rk], M[p] = M[p], M[rk]
        for i in range(len(M)):
            if i != rk and M[i][c] != 0:
                f = M[i][c] / M[rk][c]; M[i] = [a - f*b for a, b in zip(M[i], M[rk])]
        rk += 1
    return rk

def inv(A):
    n = len(A); M = [[Fr(x) for x in r] + [Fr(int(i == j)) for j in range(n)] for i, r in enumerate(A)]
    for c in range(n):
        p = next(i for i in range(c, n) if M[i][c] != 0); M[c], M[p] = M[p], M[c]
        pv = M[c][c]; M[c] = [a / pv for a in M[c]]
        for i in range(n):
            if i != c and M[i][c] != 0:
                f = M[i][c]; M[i] = [a - f*b for a, b in zip(M[i], M[c])]
    return [r[n:] for r in M]

def same_order(WE, WS, n):
    A = []
    for r in WE:
        if rank(A + [r]) > len(A): A.append(r)
    if len(A) < n: return False, "rank(E) < n: induced relation is not an order"
    WS = WS[:n]
    Ai = inv(A)
    L = [[sum(Fr(WS[i][k]) * Ai[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
    ok = all(L[i][j] == 0 for i in range(n) for j in range(i+1, n)) and all(L[i][i] > 0 for i in range(n))
    return ok, L

if __name__ == '__main__':
    for name in sys.argv[1:]:
        out = subprocess.run(['Singular', '-q', f'{name}_order.sing'], capture_output=True, text=True).stdout
        out = ' '.join(out.split())
        lm = re.search(r'LMTHETA (.*?) ROWS_WS', out).group(1)
        n = len(re.findall(r'_\[\d+\]', lm))
        WE = parse(out, 'WE', n); WS = parse(out, 'WS', n)
        ok, L = same_order(WE, WS, n)
        print(name, "LM(Theta):", lm, "| W*E:", WE, "| native:", WS, "| SAME ORDER" if ok else f"| MISMATCH {L}")
