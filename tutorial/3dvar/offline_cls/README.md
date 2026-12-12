# pyPDAF tutorial: 3D-Var in offline mode with a 2D model with 2 fields - class-based variant

This directory contains the class-based Python version of the PDAF
tutorial `tutorial/3dvar/offline` (PDAF V3.2). It shows the 3D
variational methods of PDAF in the offline mode:

| subtype | Method                                           |
|---------|--------------------------------------------------|
| 0       | 3D-Var with parameterized covariance matrix B    |
| 1       | 3D ensemble Var (3DEnVar), ensemble transformation with LESTKF |
| 2       | 3D ensemble Var (3DEnVar), ensemble transformation with ESTKF  |
| 3       | hybrid 3D-Var, ensemble transformation with LESTKF |
| 4       | hybrid 3D-Var, ensemble transformation with ESTKF  |

The DA method is set to 3D-Var (`filtertype = 200`) in `init_pdaf`.
The code is based on `../../ensemble/offline_cls`; the structure,
the classes, and the program flow are the same (see
`../../ensemble/offline_cls/README.md`):

```python
pe   = init_parallel_pdaf(1)     # Parallel
grid = initialize_grid(pe)       # ModelGrid
das  = init_pdaf(pe, grid)       # DASystem: creates all objects, calls pyPDAF.init
assimilate_pdaf(das)             # pyPDAF.PDAF3.assim_offline_3dvar_all(...)
finalize_pdaf(das)
```

## Covariance matrix and control vector transformation

In this tutorial, the square-root of the background error covariance
matrix, B^1/2, is computed from the first `dim_cvec` members of the
ensemble in `../../inputs`: its columns are the ensemble
perturbations scaled by `1/sqrt(dim_cvec-1)`. The control variable
transformation (CVT) applies B^1/2 to the control vector, the adjoint
CVT applies its transpose.

For ensemble and hybrid 3D-Var, the ensemble CVT uses the scaled
perturbations of the state ensemble (computed in the first iteration).
With `-mcols_cvec_ens N` the perturbations are repeated N times,
which simulates the size of the control vector that would result
from a localization of the ensemble covariances
(`dim_cvec_ens = N * dim_ens`).

## Differences to `../../ensemble/offline_cls`

New files (class with the call-back method, as in `offline_cls`):

| File                                  | Content                                                       |
|---------------------------------------|---------------------------------------------------------------|
| `src/covar_pdaf_mod.py`               | class `Covar`: `Vmat_p` (B^1/2), `Vmat_ens_p`, `mcols_cvec_ens`; method `init_covar_pdaf` |
| `src/cvt_cb_pdaf.py`                  | class `Cvt`, method `cvt_cb_pdaf` (CVT, `Vmat_p @ v_p`)        |
| `src/cvt_adj_cb_pdaf.py`              | class `CvtAdj`, method `cvt_adj_cb_pdaf` (adjoint CVT)        |
| `src/cvt_ens_cb_pdaf.py`              | class `CvtEns`, method `cvt_ens_cb_pdaf` (ensemble CVT)       |
| `src/cvt_adj_ens_cb_pdaf.py`          | class `CvtAdjEns`, method `cvt_adj_ens_cb_pdaf` (adjoint ensemble CVT) |
| `src/prepost_3dvar_cb_pdaf.py`        | class `Prepost3DVar`: pre/poststep for parameterized 3D-Var; standard deviations and variance computed from B^1/2 |
| `src_generic/init_3dvar_cb_pdaf.py`   | class `Init3DVar`: initialization of the state for parameterized 3D-Var |

Changed files:

* `src/init_pdaf.py`: `filtertype = 200`, `dim_ens = dim_cvec = 1` as
  defaults, `dim_cvec_ens = dim_ens * mcols_cvec_ens`; `pyPDAF.init`
  with 5 integer and 2 real parameters (`type_opt`, `dim_cvec`,
  `dim_cvec_ens`, `beta_3dvar`) and `init_3dvar_cb_pdaf` for subtype 0
  or `init_ens_cb_pdaf` for the other subtypes; the 3D-Var specific
  `set_iparam` settings; call of `covar.init_covar_pdaf()`; the `DASystem`
  additionally holds `covar` and the new call-back objects
* `src_generic/assimilate_pdaf.py`: calls `pyPDAF.PDAF3.assim_offline_3dvar_all`
  with `prepost_3dvar_cb_pdaf` for subtype 0 and `prepost_cb_pdaf` otherwise
* `src/obs_A_pdafomi.py`, `obs_B_pdafomi.py`: new method `obs_op_adj`
  (`PDAFomi.obs_op_adj_gridpoint`)
* `src/callback_obs_pdafomi.py`: new methods `obs_op_lin_pdafomi` and
  `obs_op_adj_pdafomi`
* `src/parsing_pdaf.py`: option `-mcols_cvec_ens`; gets the `Covar` object
* `main.py`: description

All other files are identical to those in `../../ensemble/offline_cls`.

## Running

The program has to be started in this directory (the input paths
are relative) and writes its output files into the current directory.
These are the cases of the Fortran tests:

```bash
# 3D-Var (type_opt: 1=LBFGS, 2=CG+, 3=plain CG)
python main.py -dim_ens 1 -dim_cvec 9 -subtype 0 -type_opt 1 -write_ens T
python main.py -dim_ens 1 -dim_cvec 9 -subtype 0 -type_opt 2 -write_ens T
python main.py -dim_ens 1 -dim_cvec 9 -subtype 0 -type_opt 3 -write_ens T
# 3D ensemble Var with LESTKF (subtype 1) or ESTKF (subtype 2)
python main.py -dim_ens 9 -subtype 1 -type_opt 2 -write_ens T
python main.py -dim_ens 9 -subtype 2 -type_opt 3 -write_ens T
python main.py -dim_ens 9 -subtype 2 -type_opt 2 -type_ens_init 2 -write_ens T
# hybrid 3D-Var with LESTKF (subtype 3) or ESTKF (subtype 4)
python main.py -dim_ens 9 -dim_cvec 9 -subtype 3 -type_opt 2 -write_ens T
python main.py -dim_ens 9 -dim_cvec 9 -subtype 4 -type_opt 3 -write_ens T
```

Further options: `-beta_3dvar` (hybrid weight, default 0.5),
`-mcols_cvec_ens`, `-write_var T` (for subtype 0 the variance of B), and
the options of the ensemble tutorial (see `src_generic/init_pdaf_parse.py`
and `src/parsing_pdaf.py`). If pyPDAF is built with OpenMP, set
`OMP_NUM_THREADS` (e.g. to 1).

## Verification

The output files of the 12 cases of the Fortran tests (all subtypes with
the solvers 1, 2, 3 as in `tutorial/3dvar/runtests.sh`, and
`-type_ens_init 2`) agree with the reference outputs in
`tutorial/verification/3dvar_offline_*` (2026-12-11):

* 3D-Var and 3DEnVar: differences < 1e-14 (with `-type_ens_init 2`: 9.8e-14)
* hybrid 3D-Var: differences < 1.3e-14 with CG, < 7e-13 with CG+
  (the iterative solver amplifies round-off differences; the Fortran
  tests use the limit 1e-9)

Further checked: `-mcols_cvec_ens 2`, `-type_ens_init 3`, and
`-write_var T` for subtype 0, where the variance of B agrees with the
sample variance of the ensemble members 1 to 9 (< 4e-16).

## Requirements and differences to the Fortran version

See `../../ensemble/online/README.md`.
