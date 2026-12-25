# sgbasis: SAGBI–Gröbner bases under composition with induced orders

SINGULAR code and experimental data for the paper

> J. A. Khan, *SAGBI–Gröbner bases under composition with induced monomial orders*, manuscript (2026).

Let Θ = (θ1,…,θn) be polynomials in T = K[y1,…,ym] with a monomial order ≻. Let E be the exponent matrix of the leading monomials of the θi, and suppose rank E = n. The paper shows that S is an SG-basis of an ideal I of a subalgebra A ⊆ K[x1,…,xn] for the induced order ≻_Θ if and only if S∘Θ is an SG-basis of I∘Θ in A∘Θ for ≻. This repository contains:

- the procedures the paper uses;
- a corrected `sagbigrob.lib`;
- the scripts and logs behind Tables 2 and 3, with the times of all single steps.

Tested with Singular 4.3.2. This is version 1.1; see [CHANGES.md](CHANGES.md).

## Layout

| Path | Content |
|---|---|
| `lib/sgbasis.lib` | `SGBasis` (completion procedure; optional tests of the input), `sgCheck` (criterion on S-polynomials), `sgSagbiCheck` (criterion for SAGBI bases), `sgCertify` (all source checks at once), `sgMissing`, `sgMember`, `sgPairLambdas`, `sgSameOrder`, `sgInducedRing`, `sgMonComp` (monomial substitution, for any induced order), `SGcomp` (compute for the induced order, then compose). This copy loads the distributed `sagbigrob.lib`. |
| `lib/sgcomp.lib` | Helper library from [sgcomp](https://github.com/junaidalamkhan-stack/sgcomp): order matrices and exponent matrices. |
| `patch/sagbigrob_fixed.lib` | Corrected `sagbigrob.lib` (v4.4.0.4): `SGB` stopping test, `LTGS` ordering and coefficient indexing, no global ring `r` needed. See `PATCH_NOTES.md`. |
| `patch/sagbigrob_fix.patch` | Unified diff against `Singular/LIB/sagbigrob.lib` (spielwiese). |
| `patch/sgbasis.lib` | The same `sgbasis.lib`, loading `sagbigrob_fixed.lib` (used for the rows “corrected `SGB`” of Table 3). |
| `patch/test_*.sing` | Tests of the corrections. |
| `examples/` | `SGcomp_example.sing`; `paper_examples.sing` (Examples 4.1 and 4.2 and Remark 5.1 of the paper); `checks_v1.1.sing` with its output (an incomplete `H`, Section 5.2; the order test, Section 5.1; a weighted induced order, Section 3.2; the scalar κ(λ), Proposition 3.3); checks of `sagbi` under weighted and matrix orderings. |
| `experiments/` | The 50 examples (Θ2–Θ11 × G2–G6): data (`examples*.json`), generators (`gen_rev.py`, `examples_w.py`), `scripts/`, `logs*/`, `results*.csv`, `run.sh`, `maketables.py`, and `ordcheck/`. |
| `archive_v1.0/` | Scripts, logs and tables of version 1.0 (first series of runs, 580 s of elapsed time per run). |

## Usage

```sh
export SINGULARPATH=$PWD/lib             # original sagbigrob.lib
# export SINGULARPATH=$PWD/patch:$PWD/lib   # corrected sagbigrob.lib
Singular -q examples/SGcomp_example.sing
```

Here is a minimal session:

```
LIB "sgbasis.lib";
ring R = 0,(x,y,z),dp;  ideal G = x2, y2, xy+y;  ideal F = x2*y2+xy+y, (xy+y)^2-x2;
ring T = 0,(x,y,z),lp;  ideal Theta = x+y+z+1, xy+y2+z+1, xz+y2+z;
list L = SGcomp(R, "G", "F", Theta, "SGBasis");   // L[1]: SAGBI basis of A∘Θ, L[2]: SG-basis of I∘Θ
```

`SGcomp` looks for a `dp`, `Dp` or `lp` ordering on a permutation of the source variables that equals the induced order W·E. If there is none, it computes with the monomial substitution LM(Θ) in the target ring (`sgMonComp`). It raises an error if rank E < n. Do not use weighted or matrix orderings with `sagbi` of `sagbi.lib` 4.3.2: it can return wrong answers there (see `examples/sagbi_weighted_orders.sing`).

`SGBasis(F, H)` assumes that `H` is a SAGBI basis and that `F` lies in K[H]. `SGBasis(F, H, 1)` tests both and stops with an error if a test fails.

## Reproducing the tables

From `experiments/`, `./run.sh NAME KIND LIBDIR LOGDIR` starts one Singular process with a CPU limit (`CPU=900` seconds) and an address-space limit (`MEMKB=4400000`), and writes `LOGDIR/NAME_KIND.log`. `LIBDIR` is the folder with the libraries, relative to the parent folder: `lib` or `patch`. The log of a run contains the CPU times in ms, the peak memory and the exit code.

- **Table 2** (`SGBasis`): `K*_comp.sing` (Θ2–Θ8) and `K*_wcomp.sing` (Θ9–Θ11), `K*_mixed.sing`, `K*_direct.sing`; then `K*_verify.sing` compares the results in the target ring. Run the comp script first, because the others read the files that it writes to `res/`. The lines `CERT` give the six failure counts of `sgCertify`.
- **Table 3** (`SGB`): `K*_compSGB.sing` and `K*_dirSGB.sing`, with `lib` (logs in `logs_sgb/`) for the distributed `SGB` and `patch` (logs in `logs_sgbfix/`) for the corrected `SGB`.
- **Order checks**: `ordcheck/ordcheck.py` runs `ordcheck/K*_order.sing`; the output `ordcheck.out` has 35 lines "SAME ORDER".
- `python3 maketables.py OUTDIR` turns the logs into the CSV files and four detailed LaTeX tables with the times of the single steps. Tables 2 and 3 of the paper give the total times: Table 2 those of `results.csv` and `results_weighted.csv`, Table 3 those of `results_sgb.csv` and `results_sgbfix.csv`. An asterisk in Table 3 means that the column `comp_miss` or `direct_miss` is not 0.

The intermediate `.res` files are not included.

The numbers in this file are those of the paper. Comments in `examples/*.sing` and `patch/PATCH_NOTES.md` still use the numbers of an earlier draft; there, Tables 5 and 6 are the two parts of Table 3, and Example 4.3 is Example 4.1.

## License

GPL-3.0-or-later (see `LICENSE`). `patch/sagbigrob_fixed.lib` and `patch/sagbigrob_fix.patch` are derived from `sagbigrob.lib` of the Singular distribution, which is licensed under the GPL.
