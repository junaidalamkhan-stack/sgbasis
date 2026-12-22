# sgbasis: SAGBI–Gröbner bases under composition with induced orders

SINGULAR code and experimental data for the paper

> J. A. Khan, *SAGBI–Gröbner bases under composition with induced monomial orders*, manuscript (2026).

Let Θ = (θ1,…,θn) be polynomials in T = K[y1,…,ym] with a monomial order ≻. Let E be the exponent matrix of the leading monomials of the θi, and suppose rank E = n. The paper shows that S is an SG-basis of an ideal I of a subalgebra A ⊆ K[x1,…,xn] for the induced order ≻_Θ if and only if S∘Θ is an SG-basis of I∘Θ in A∘Θ for ≻. This repository contains:

- the procedures the paper uses;
- a corrected `sagbigrob.lib`;
- the scripts and logs behind Tables 1–3.

Tested with Singular 4.3.2.

## Layout

| Path | Content |
|---|---|
| `lib/sgbasis.lib` | `SGBasis` (certified completion procedure), `sgCheck` (syzygy criterion), `sgMissing`, `sgMember`, `sgPairLambdas`, `sgSameOrder`, `sgInducedRing`, `SGcomp` (compute in the source ring with the induced order, then compose). This copy loads the distributed `sagbigrob.lib`. |
| `lib/sgcomp.lib` | Helper library from [sgcomp](https://github.com/junaidalamkhan-stack/sgcomp): order matrices and exponent matrices. |
| `patch/sagbigrob_fixed.lib` | Corrected `sagbigrob.lib` (v4.4.0.4): `SGB` stopping test, `LTGS` ordering and coefficient indexing, no global ring `r` needed. See `PATCH_NOTES.md`. |
| `patch/sagbigrob_fix.patch` | Unified diff against `Singular/LIB/sagbigrob.lib` (spielwiese). |
| `patch/sgbasis.lib` | The same `sgbasis.lib`, loading `sagbigrob_fixed.lib` (used for Table 2). |
| `patch/test_*.sing` | Tests of the corrections. |
| `examples/` | `SGcomp_example.sing`; `paper_examples.sing` (Examples 4.2 and 4.3 and Remark 5.1 of the paper); checks of `sagbi` under weighted and matrix orderings. |
| `experiments/` | The 35 examples (Θ2–Θ8 × G2–G6): `examples4.json` and `examples5.json`, the generators `gen2.py` and `gen3.py`, `scripts/`, `logs*/`, `results*.csv`, and `ordcheck.py` with `ordcheck.out`. |

## Usage

```sh
export SINGULARPATH=$PWD/lib:            # original sagbigrob.lib
# export SINGULARPATH=$PWD/patch:$PWD/lib:   # corrected sagbigrob.lib
Singular -q examples/SGcomp_example.sing
```

Here is a minimal session:

```
LIB "sgbasis.lib";
ring R = 0,(x,y,z),dp;  ideal G = x2, y2, xy+y;  ideal F = x2*y2+xy+y, (xy+y)^2-x2;
ring T = 0,(x,y,z),lp;  ideal Theta = x+y+z+1, xy+y2+z+1, xz+y2+z;
list L = SGcomp(R, "G", "F", Theta, "SGBasis");   // L[1]: SAGBI basis of A∘Θ, L[2]: SG-basis of I∘Θ
```

`SGcomp` finds a `dp`, `Dp` or `lp` ordering on a permutation of the source variables that equals the induced order W·E, and raises an error if none exists or if rank E < n. Do not use weighted or matrix orderings with `sagbi` of `sagbi.lib` 4.3.2: it can return wrong answers there (see `examples/sagbi_weighted_orders.sing`).

## Reproducing the tables

Run the scripts from `experiments/scripts/` with `SINGULARPATH` set as above. Each one prints `RESULT …` lines with CPU times in ms.

- **Table 3** (certified): `K*_comp.sing`, `K*_direct.sing`, `K*_verify.sing`. Run `*_comp.sing` before `*_verify.sing`, because it writes the `.res` files that the verification reads.
- **Tables 1 and 2**: `K*_compSGB.sing` and `K*_dirSGB.sing`. Use `lib/` for Table 1 and `patch/` for Table 2.
- **Order checks**: `K*_order.sing` and `ordcheck.py`, which gives "35 SAME ORDER". Run `K*_srccheck.sing` to certify the source SG-bases.

The limit is 580 s of CPU time per run. The `.res` intermediate files (up to 100 MB) are not included.

## License

GPL-3.0-or-later (see `LICENSE`). `patch/sagbigrob_fixed.lib` and `patch/sagbigrob_fix.patch` are derived from `sagbigrob.lib` of the Singular distribution, which is licensed under the GPL.
