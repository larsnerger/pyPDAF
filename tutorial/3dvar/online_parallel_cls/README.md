# pyPDAF tutorial: 3D-Var in online mode with a parallelized 2D model - class-based PDAF code

This directory contains the class-based Python version of the PDAF
tutorial `tutorial/3dvar/online_parallel` (PDAF V3.2). It is a variant
of `../online_cls` in which the model is parallelized by a domain
decomposition, as in `../../ensemble/online_parallel_cls`. Each model
task can run on several MPI processes. In addition, for the parallel
solvers (`type_opt` 12 and 13) the control vector is distributed over
the processes of the analysis, as in `../offline_parallel_cls`.

The methods (subtypes 0 to 4) are those of `../offline_cls` (see
`../offline_cls/README.md`). For parameterized 3D-Var a single model
task is integrated (`dim_ens = 1`), for ensemble and hybrid 3D-Var each
ensemble member is integrated by its own model task.

## File structure

| Directory           | Content                                                              |
|---------------------|----------------------------------------------------------------------|
| `main.py`           | Main program - as in `../../ensemble/online_parallel_cls`            |
| `src/`              | The parallelized model - identical to `../../ensemble/online_parallel_cls` |
| `src_pdaf/`         | Case-specific user code for PDAF (class-based)                       |
| `src_pdaf_generic/` | Generic user code for PDAF (class-based)                             |

## Origin of the files

The variant combines the parallel model with the 3D-Var code:

* from `../../ensemble/online_parallel_cls`: the model (`main.py`, `src/`;
  `src/` is identical), and the files for the domain decomposition
  (`src_pdaf/model_pdaf_mod.py`, `statevector_pdaf_mod.py`, `io_pdaf_mod.py`,
  `coll_state_cb_pdaf.py`, `dist_state_cb_pdaf.py`,
  `src_pdaf_generic/init_parallel_pdaf.py`)
* from `../offline_parallel_cls/src` (identical except for the revision
  history): `obs_A_pdafomi.py`, `obs_B_pdafomi.py`, `callback_obs_pdafomi.py`,
  `parsing_pdaf.py`, `cvt_cb_pdaf.py`, `cvt_adj_cb_pdaf.py`, `cvt_ens_cb_pdaf.py`,
  `cvt_adj_ens_cb_pdaf.py`, `prepost_3dvar_cb_pdaf.py`
* `src_pdaf/covar_pdaf_mod.py`: as in `../offline_parallel_cls`, but the
  screen output is done by process 0 of `COMM_ens`. As `init_pdaf` is
  executed by all processes, the decomposition of the control vector is
  initialized with the communicator of each model task (`COMM_model`),
  which has the same size as `COMM_assim`.
* from `../online_cls`: `src_pdaf_generic/assimilate_pdaf.py`
  (`pyPDAF.PDAF3.assimilate_3dvar_all`) and `src_pdaf/init_pdaf.py`, with the
  process-local coordinates `coords_x_p`, `coords_y_p`, the call of
  `covar.init_cvec_decomp_pdaf`, and the process-local dimensions of the
  control vectors in the call to `pyPDAF.init`
* from `../offline_cls`: `src_pdaf_generic/init_3dvar_cb_pdaf.py`

All other files are identical to those in `../../ensemble/online_parallel_cls`.

## Running

The program has to be started in this directory (the input paths
are relative) and writes its output files into the current directory.
The number of processes is the number of model tasks (`dim_ens`) times
the number of processes per model task. These are the cases of the
Fortran tests:

```bash
V3="-dim_ens 1 -dim_cvec 9 -subtype 0"     # 3D-Var
VE="-dim_ens 9"                             # 3D ensemble Var
VH="-dim_ens 9 -dim_cvec 9"                 # hybrid 3D-Var
mpiexec -n 2  python main.py $V3 -type_opt 1
mpiexec -n 2  python main.py $V3 -type_opt 12
mpiexec -n 4  python main.py $V3 -type_opt 13
mpiexec -n 18 python main.py $VE -subtype 1 -type_opt 12
mpiexec -n 18 python main.py $VE -subtype 2 -type_opt 13
mpiexec -n 18 python main.py $VH -subtype 3 -type_opt 13
mpiexec -n 18 python main.py $VH -subtype 4 -type_opt 12
mpiexec -n 18 python main.py $VE -subtype 2 -type_opt 12 -type_ens_init 2
mpiexec -n 4  python main.py -use_pdaf F    # Model run without data assimilation
```

(In zsh, use e.g. `${=V3}` so that the variables are split into words.)
With conda-forge's MPICH on macOS, set `FI_PROVIDER=tcp` (see
`install_pypdaf_manually.txt`). If pyPDAF is built with OpenMP, set
`OMP_NUM_THREADS` (e.g. to 1).

## Verification

(2026-12-11)

* The 8 cases above agree with the reference outputs of the serial
  Fortran tutorial in `tutorial/verification/3dvar_online_*` (as in the
  Fortran tests, the parallel solvers 12 and 13 are compared with the
  references for the solvers 2 and 3): differences < 8e-14 with CG,
  < 7e-13 with CG+, and 1.2e-11 for 3D-Var with LBFGS (as in `../online_cls`,
  where the difference appears from analysis step 12 on; the iterative
  solvers amplify round-off differences; the Fortran tests use the limit 1e-9)
* With one process per model task, the outputs of the 12 cases of
  `../online_cls` are bit-identical to `../online_cls`
* The model run without PDAF on 4 processes is bit-identical to `../online_cls`

## Requirements and differences to the Fortran version

See `../../ensemble/online/README.md`.
