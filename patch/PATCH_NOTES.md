# sagbigrob.lib: corrected version (4.4.0.4, Dec 2026)

Base: the current source from
https://github.com/Singular/Singular/blob/spielwiese/Singular/LIB/sagbigrob.lib
(version string 4.4.0.3). The copy shipped with Singular 4.3.2 has the same logic.
`sagbigrob_fix.patch` is a unified diff against that file;
`sagbigrob_fixed.lib` is the patched library.

## Changes
1. **SGB stopping test.**
   - Before: the loop ended once `size(SB)` was unchanged by the *last*
     reduction of a pass. Elements added earlier in that pass then never had
     their S-polynomials formed.
   - Now: the loop repeats until a whole pass adds nothing.
   - Zero generators of the input are removed first.
   - `sagbi(A)` is computed once.
   - The debug print `Red;` is removed.
2. **LTGS ordering.**
   - Before: the auxiliary ring R1 had ordering (dp(m),dp(n)) whatever the
     basering's order.
   - Now: R1 is built with `ringlist`, as (dp(m), ordering of the basering).
     Leading terms in R1 therefore agree with the basering.
3. **LTGS indexing.**
   - Before: the syzygies coming from toric relations took their coefficients
     with respect to `std(G)`. That ideal can have fewer generators, or a
     different order, than G = leading monomials of I, for example when two
     generators share a leading monomial.
   - Now: the coefficients come from `lift(G, ...)`, so they attach to the
     right generators.
   - See `test_LTGS_index_original.sing` against `test_LTGS_index_fixed.sing`:
     the original attaches the toric syzygies to the 1st generator instead of
     the 3rd.
4. **No global ring named `r`.** SGGS now uses `def bsr=basering;`. With the
   other changes, the procedures no longer need the basering to be called `r`.
5. **Optional flags.** SGNF, SGGS, LTGS and SPOLY take an optional last
   argument 1, meaning "A is already a SAGBI basis, do not recompute
   sagbi(A)". Calls without the flag behave as before.

## Checks
- `test_SGB_fixed.sing`:
  - G={x2,y2,xy+y}, F={x2y2+xy+y,(xy+y)^2-x2} in dp. The output has
    6 elements and lacks no leading monomial (`sgMissing` = 0, against
    `SGBasis` of sgbasis.lib). The criterion check (`sgCheck`) gives 0.
  - The two documented examples of the library give complete bases.
- Paper, Table 6: the examples of Table 5 rerun. Every output that finished is complete.
  - Before the fix, 7 composed outputs and 1 direct output were incomplete.
  - The lex run Θ6,G2 that ran out of memory now finishes in 0.08 s.

## Not done
- Nothing has been submitted to the Singular repository. Pull request, mail to
  the maintainers, or a new release: that is your decision.
