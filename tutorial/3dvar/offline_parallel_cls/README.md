# pyPDAF tutorial: 3D-Var in offline mode with domain decomposition - class-based variant

This directory contains the class-based Python version of the PDAF
tutorial `tutorial/3dvar/offline_parallel` (PDAF V3.2). It is a variant
of `../offline_cls` in which the state vector is distributed over the
MPI processes by a domain decomposition. In addition, for the parallel
solvers (`type_opt` 12 and 13) the control vector is distributed over
the processes.

The methods (subtypes 0 to 4), the structure, the classes, and the
program flow are the same as in `../offline_cls` (see
`../offline_cls/README.md`).

## Parallelization

**Domain decomposition of the state:** as in
`../../ensemble/offline_parallel_cls`, `initialize_grid` decomposes the
model grid (36 x 18) in the x-direction into `nproc_ens` sub-domains of
equal size `nx_p = nx / nproc_ens` (number of processes 1, 2, 3, 4, 6, 9,
12, or 18). The matrices `Vmat_p` (B^1/2) and `Vmat_ens_p` hold the rows
for the process-local sub-domain. Thus the adjoint control variable
transformations (`V^T x`) give partial sums that are added over all
processes with `MPI_Allreduce`.

**Distributed control vector:** for the parallel solvers (`type_opt` 12:
parallel CG+, 13: parallel CG) the control vector is distributed over
the processes. `Covar.init_cvec_decomp_pdaf` initializes the process-local
dimensions and offsets (`dims_cv_p`, `off_cv_p` and `dims_cv_ens_p`,
`off_cv_ens_p`); the first `dim_cvec mod nproc` processes get one element
more. The process-local dimensions are given to `pyPDAF.init`. In the
control variable transformation, the global control vector is first
gathered (`MPI_Allgatherv`); in the adjoint transformation each process
keeps its part of the result. With more processes than elements of the
control vector, some processes have a control vector of length 0
(e.g. `dim_cvec = 9` on 12 processes).

## Differences to `../offline_cls`

* `src/model_pdaf_mod.py`, `initialize_grid.py`, `io_pdaf_mod.py`,
  `statevector_pdaf_mod.py`: domain decomposition, identical to
  `../../ensemble/offline_parallel_cls/src`
* `src/obs_A_pdafomi.py`, `obs_B_pdafomi.py`: observations on the
  process sub-domain as in `../../ensemble/offline_parallel_cls`, plus
  the method `obs_op_adj`
* `src/covar_pdaf_mod.py`: arrays for the decomposition of the control
  vectors and method `init_cvec_decomp_pdaf`
* `src/cvt_cb_pdaf.py`, `cvt_adj_cb_pdaf.py`, `cvt_ens_cb_pdaf.py`,
  `cvt_adj_ens_cb_pdaf.py`: MPI operations for the distributed state and
  control vectors (mpi4py); the classes get `apm` and `pe` in addition to
  `covar`
* `src/init_pdaf.py`: calls `covar.init_cvec_decomp_pdaf` and gives the
  process-local dimensions of the control vectors to `pyPDAF.init`
* `main.py`: description

All other files are identical to those in `../offline_cls`.

## Running

The program has to be started in this directory (the input paths
are relative) and writes its output files into the current directory.
These are the cases of the Fortran tests:

```bash
V3="-dim_ens 1 -dim_cvec 9 -subtype 0 -write_ens T"   # 3D-Var
VE="-dim_ens 9 -write_ens T"                           # 3D ensemble Var
VH="-dim_ens 9 -dim_cvec 9 -write_ens T"               # hybrid 3D-Var
mpiexec -n 4  python main.py $V3 -type_opt 1
mpiexec -n 4  python main.py $V3 -type_opt 2
mpiexec -n 4  python main.py $V3 -type_opt 12
mpiexec -n 12 python main.py $V3 -type_opt 13
mpiexec -n 4  python main.py $VE -subtype 1 -type_opt 12
mpiexec -n 4  python main.py $VE -subtype 2 -type_opt 13
mpiexec -n 12 python main.py $VE -subtype 2 -type_opt 12
mpiexec -n 4  python main.py $VH -subtype 3 -type_opt 12
mpiexec -n 12 python main.py $VH -subtype 4 -type_opt 13
mpiexec -n 4  python main.py $VE -subtype 2 -type_opt 12 -type_ens_init 2
```

(In zsh, use e.g. `${=V3}` so that the variables are split into words.)
With conda-forge's MPICH on macOS, set `FI_PROVIDER=tcp` (see
`install_pypdaf_manually.txt`). If pyPDAF is built with OpenMP, set
`OMP_NUM_THREADS` (e.g. to 1).

The cases with 12 processes have processes with control vectors of
length 0. This requires pyPDAF.mine from 2026-12-11 or later (fix of
the call-back interface for arrays of length 0).

## Verification

(2026-12-11)

* The 10 cases above agree with the reference outputs of the serial
  Fortran tutorial in `tutorial/verification/3dvar_offline_*` (as in the
  Fortran tests, the parallel solvers 12 and 13 are compared with the
  references for the solvers 2 and 3): differences < 4e-14, with CG+
  < 7e-13 for 3D-Var (`type_opt` 2 and 12) and 3DEnVar with
  `-type_ens_init 2`, and 1.7e-12 for 3D-LEnVar (`type_opt` 12)
  (pyPDAF.mine of 2026-12-11, in which MPI is initialized by PDAF;
  if MPI is initialized by mpi4py, the global sums differ by round-off)
* On a single process, the outputs of the 12 cases of `../offline_cls`
  are bit-identical to `../offline_cls`
* `-mcols_cvec_ens 2` with `-subtype 2 -type_opt 12` on 4 processes
  agrees with `../offline_cls` (`-type_opt 2`, 1 process) to 3.1e-14

## Requirements and differences to the Fortran version

See `../../ensemble/online/README.md`.
