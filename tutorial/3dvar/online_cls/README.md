# pyPDAF tutorial: 3D-Var in online mode with a 2D model with 2 fields - class-based PDAF code

This directory contains the class-based Python version of the PDAF
tutorial `tutorial/3dvar/online` (PDAF V3.2). It shows the 3D
variational methods of PDAF in the online mode:

| subtype | Method                                           |
|---------|--------------------------------------------------|
| 0       | 3D-Var with parameterized covariance matrix B    |
| 1       | 3D ensemble Var (3DEnVar), ensemble transformation with LESTKF |
| 2       | 3D ensemble Var (3DEnVar), ensemble transformation with ESTKF  |
| 3       | hybrid 3D-Var, ensemble transformation with LESTKF |
| 4       | hybrid 3D-Var, ensemble transformation with ESTKF  |

The code combines `../../ensemble/online_cls` (online coupling with
the unchanged model, class-based PDAF code) with the 3D-Var parts of
`../offline_cls`. For parameterized 3D-Var, a single model state is
integrated (`dim_ens = 1`, 1 process). For ensemble and hybrid 3D-Var,
the ensemble is integrated fully parallel (one process per member).

## File structure

| Directory           | Content                                                              |
|---------------------|----------------------------------------------------------------------|
| `main.py`           | Main program - as in `../../ensemble/online_cls`                     |
| `src/`              | The model - identical to `../../ensemble/online_cls`                 |
| `src_pdaf/`         | Case-specific user code for PDAF (class-based)                       |
| `src_pdaf_generic/` | Generic user code for PDAF (class-based)                             |

As in `online_cls`, the model calls the PDAF interface routines
without arguments (`init_parallel_pdaf(1)`, `init_pdaf()`,
`assimilate_pdaf()`, `finalize_pdaf()`), and the PDAF side keeps its
objects in the module variables `init_parallel_pdaf.pe`,
`init_pdaf.das`, and `model_pdaf_mod.model`.

## Differences to `../../ensemble/online_cls`

These are the same changes as from `../../ensemble/offline_cls` to
`../offline_cls` (see `../offline_cls/README.md` for the covariance
matrix and the control variable transformation):

* Files copied unchanged from `../offline_cls`:
  * new: `src_pdaf/covar_pdaf_mod.py`, `cvt_cb_pdaf.py`, `cvt_adj_cb_pdaf.py`,
    `cvt_ens_cb_pdaf.py`, `cvt_adj_ens_cb_pdaf.py`, `prepost_3dvar_cb_pdaf.py`,
    `src_pdaf_generic/init_3dvar_cb_pdaf.py`
  * changed: `src_pdaf/obs_A_pdafomi.py`, `obs_B_pdafomi.py` (method `obs_op_adj`),
    `callback_obs_pdafomi.py` (`obs_op_lin_pdafomi`, `obs_op_adj_pdafomi`),
    `parsing_pdaf.py` (option `-mcols_cvec_ens`)

  (The corresponding files of `ensemble/offline_cls` and `ensemble/online_cls`
  are identical.)
* `src_pdaf/init_pdaf.py`: as in `../offline_cls` (`filtertype = 200`,
  `pyPDAF.init` with the 3D-Var parameters and `init_3dvar_cb_pdaf` for
  subtype 0, 3D-Var settings, `covar.init_covar_pdaf()`); in addition
  `pyPDAF.init_forecast` is called with `prepost_3dvar_cb_pdaf` for
  subtype 0 and `prepost_cb_pdaf` otherwise
* `src_pdaf_generic/assimilate_pdaf.py`: calls `pyPDAF.PDAF3.assimilate_3dvar_all`
* `main.py`: description

All other files are identical to those in `../../ensemble/online_cls`.

### Input files

As in the Fortran tutorials, the input files are read from `tutorial/inputs`
(`../../inputs`), which is shared by the ensemble and 3D-Var tutorials.

## Running

The program has to be started in this directory (the input paths
are relative) and writes its output files into the current directory.
These are the cases of the Fortran tests:

```bash
# 3D-Var (type_opt: 1=LBFGS, 2=CG+, 3=plain CG)
python main.py -dim_ens 1 -dim_cvec 9 -subtype 0 -type_opt 1
python main.py -dim_ens 1 -dim_cvec 9 -subtype 0 -type_opt 2
python main.py -dim_ens 1 -dim_cvec 9 -subtype 0 -type_opt 3
# 3D ensemble Var with LESTKF (subtype 1) or ESTKF (subtype 2)
mpiexec -n 9 python main.py -dim_ens 9 -subtype 1 -type_opt 2
mpiexec -n 9 python main.py -dim_ens 9 -subtype 2 -type_opt 3
mpiexec -n 9 python main.py -dim_ens 9 -subtype 2 -type_opt 2 -type_ens_init 2
# hybrid 3D-Var with LESTKF (subtype 3) or ESTKF (subtype 4)
mpiexec -n 9 python main.py -dim_ens 9 -dim_cvec 9 -subtype 3 -type_opt 2
mpiexec -n 9 python main.py -dim_ens 9 -dim_cvec 9 -subtype 4 -type_opt 3
```

With conda-forge's MPICH on macOS, set `FI_PROVIDER=tcp` (see
`install_pypdaf_manually.txt`). If pyPDAF is built with OpenMP, set
`OMP_NUM_THREADS` (e.g. to 1).

## Verification

The output files of the 12 cases of the Fortran tests (all subtypes with
the solvers 1, 2, 3 as in `tutorial/3dvar/runtests.sh`, and
`-type_ens_init 2`; 10 analysis steps each) agree with the reference
outputs in `tutorial/verification/3dvar_online_*` (2026-12-11):

* with CG: differences < 4e-14
* with CG+: differences < 7e-13
* 3D-Var with LBFGS: differences < 1e-14 up to step 10, 8.6e-12 from step 12
  on (the iterative solvers amplify round-off differences; the Fortran
  tests use the limit 1e-9)

Further checked: the model run without PDAF (`-use_pdaf F`) is
bit-identical to `../../ensemble/online_cls`, and `-write_var T` runs
for subtype 0.

## Requirements and differences to the Fortran version

See `../../ensemble/online/README.md`.
