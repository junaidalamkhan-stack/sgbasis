# Version 1.1 (2026-12-23)

Changes in `lib/sgbasis.lib` (and in its copy in `patch/`):

- `sgSameOrder`: rows that depend on earlier rows are now removed in both matrices. Version 1.0 removed them only in one matrix, and a dependent row among the first n rows of W·E could make it reject two equal orders (example: Θ = (v, w) in K[u, v, w] with lp).
- `sgSagbiCheck(H)`: SAGBI criterion, by subduction of the binomial relations of LM(H).
- `sgCertify(G, F, H, S)`: six counts of failed source checks (K[H] = K[G], SAGBI criterion, F in K[H], F and all S-polynomials reduce to zero by S).
- `SGBasis(F, H, 1)`: tests H and F before the computation.
- `sgMonComp` and `SGcomp`: induced orders that are not dp, Dp or lp on permuted variables are treated through the monomial substitution LM(Θ).
- `SGcomp` also returns the CPU times of the three steps.

Experiments: new series with a third method (SG-basis in T from the transported SAGBI basis), 15 new examples with weighted induced orders, a CPU limit and a memory limit set by the operating system, separate times for all steps, and the phase in which an unfinished direct run stopped. The first series is in `archive_v1.0/`. All runs with `SGB` and with the corrected `SGB` were made under the same limits; the runs that had not finished in the first series were repeated.
