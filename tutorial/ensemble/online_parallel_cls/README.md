# pyPDAF tutorial: online mode with a parallelized 2D model - class-based PDAF code

This directory contains a variant of `../online_cls` in which the
model is parallelized by a domain decomposition, as in the Fortran
tutorial `tutorial/ensemble/online_parallel` of PDAF. Each ensemble
member (model task) can run on several MPI processes, and the
analysis step is computed in parallel on the processes of the first
model task.

As in `online_cls`, the PDAF approach for the online coupling is used:
the model code is not changed, except for inserting calls to the PDAF
interface routines. The user code for PDAF is class-based.
The version with module variables (as in `../online`) is `../online_parallel`.

## The parallelized model

The model grid (36 x 18) is decomposed in the x-direction into
`nproc_2Dmodel` sub-domains of equal size `nx_p = nx / nproc_2Dmodel`.
As in the Fortran tutorial, `nproc_2Dmodel` can be 1, 2, 3, 4, 6, 9, 12,
or 18. Each process stores the part of the fields on its sub-domain
(`fieldA_p`, `fieldB_p` with shape `(ny, nx_p)`) and the offset
`offset_x_p` of its sub-domain in the global grid. Since the fields are
shifted in the y-direction, the time stepping needs no communication.
For the output of the model without PDAF, the global fields are gathered
on process 0.

| File                      | Content                                                         |
|---------------------------|-----------------------------------------------------------------|
| `src/model_parallel_mod.py` | new: `init_parallel`, `finalize_parallel`, `abort_parallel`, communicator `COMM_2Dmodel` |
| `src/model_mod.py`        | process-local fields and coordinates, `nx_p`, `offset_x_p`      |
| `src/model_init_mod.py`   | domain decomposition; each process reads its part of the fields |
| `src/model_io_mod.py`     | `io_write_sngl` gathers the field on process 0 (MPI `Gather`)   |
| `src/model_step_mod.py`, `src/model_post_mod.py` | process-local fields; screen output only on process 0 |
| `main.py`                 | calls `init_parallel` and `finalize_parallel`                   |

MPI is initialized by mpi4py when `model_parallel_mod` is imported. The
model communicator is an mpi4py communicator object.

## Coupling with PDAF

As in the Fortran tutorial, the model calls `init_parallel_pdaf` from
`init_parallel` and provides its communicator, which contains all
processes. PDAF splits this communicator into the model tasks of the
ensemble. In the Fortran version, the communicator, rank, and size are
`inout` arguments of `init_parallel_pdaf`. In Python they are returned:

```python
COMM_2Dmodel, myproc_2Dmodel, nproc_2Dmodel = \
    init_parallel_pdaf(1, COMM_2Dmodel, myproc_2Dmodel, nproc_2Dmodel)
```

`init_parallel_pdaf` converts between the mpi4py communicator of the
model and the Fortran integer handles used by pyPDAF (`py2f`/`f2py`).
The other calls to the PDAF interface routines are the same as in
`online_cls`:

```python
init_pdaf()                # model_init_mod.initialize()
assimilate_pdaf()          # model_step_mod.stepping(), each time step
finalize_pdaf()            # model_post_mod.postprocess()
```

### Differences of the PDAF user code to `online_cls`

The PDAF user code works with the process-local state vector of the
sub-domain (`dim_state_p = 2 * nx_p * ny`):

* `src_pdaf_generic/init_parallel_pdaf.py`: gets the model communicator
  as argument (stored as `COMM_ens`) and returns the communicator
  of the model task with its rank and size
* `src_pdaf/model_pdaf_mod.py`: the protocol `ModelGrid` lists the
  process-local model variables (`nx_p`, `offset_x_p`, `fieldA_p`, ...)
* `src_pdaf/statevector_pdaf_mod.py`: field dimension `nx_p * ny`
* `src_pdaf/coll_state_cb_pdaf.py`, `dist_state_cb_pdaf.py`: process-local fields
* `src_pdaf/init_pdaf.py`: coordinates `coords_p` from the process-local
  coordinates `coords_x_p`, `coords_y_p`
* `src_pdaf/io_pdaf_mod.py`: each process reads its sub-domain from the
  ensemble, state, and covariance files; `write_field_pdaf` gathers the
  global field on process 0 of `COMM_assim`. (The Fortran tutorial
  contains the reading of the covariance file only as commented code;
  here it is implemented with a netCDF slice in the x-direction.)
* `src_pdaf/obs_A_pdafomi.py`, `obs_B_pdafomi.py`: each process uses the
  observations on its sub-domain (indices relative to the process-local
  state vector, global coordinates); `PDAFomi.gather_obs` assembles the
  full observation vector

All other files are identical to those in `online_cls`.

## Running

The program has to be started in this directory (the input paths
are relative) and writes its output files into the current directory.
The number of processes is the ensemble size times the number of
processes per model task, e.g. with 2 processes per ensemble member
(as in the Fortran tests):

```bash
mpiexec -n 18 python main.py -dim_ens 9 -filtertype 7
mpiexec -n 18 python main.py -dim_ens 9 -filtertype 6
mpiexec -n 27 python main.py -dim_ens 9 -filtertype 7 -assim_A F -assim_B T
mpiexec -n 18 python main.py -dim_ens 9 -filtertype 7 -type_ens_init 2
mpiexec -n 4 python main.py -use_pdaf F      # Model run without data assimilation
```

With conda-forge's MPICH on macOS, set `FI_PROVIDER=tcp` (see
`install_pypdaf_manually.txt`). If pyPDAF is built with OpenMP, set
`OMP_NUM_THREADS` (e.g. to 1).

## Verification

The output files of the cases above (2026-12-11):

* LESTKF (also with observation type B, `-type_ens_init 2`, `3`, `4`,
  and `-write_ens T -write_var T`), the model run without PDAF (4 and 6
  processes): bit-identical to `online_cls`
* ESTKF: agrees with `online_cls` to 1.6e-15 (the global sums of the
  analysis are computed in a different order)
* all four cases agree with the reference outputs of the Fortran tutorial
  in `tutorial/verification/ensemble_online_*` to round-off
  (differences < 1.2e-14)

## Requirements and differences to the Fortran version

See `../online/README.md`.
