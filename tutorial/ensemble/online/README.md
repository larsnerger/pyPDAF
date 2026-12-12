# pyPDAF tutorial: online mode with a 2D model with 2 fields

This directory contains the Python version of the PDAF tutorial
`tutorial/ensemble/online` (PDAF V3.2): the online coupling of
PDAF with a simple serial 2D model. The model has two fields
(`fieldA`, `fieldB`) on a 36 x 18 grid. In each time step both
fields are shifted by one grid point in the y-direction with
periodic boundary conditions. Observations of type A (of
`fieldA`) and type B (of `fieldB`) are available every second
time step.

The ensemble is integrated fully parallel, i.e. each ensemble
member runs on its own MPI process (number of processes =
ensemble size).

## Directory structure

The files and routine names correspond one-to-one to the Fortran
tutorial, so that both versions can be compared directly.

| Directory           | Content                                                              |
|---------------------|----------------------------------------------------------------------|
| `main.py`           | Main program                                                         |
| `src/`              | The model (`model_*.py`)                                             |
| `src_pdaf/`         | Case-specific user code for PDAF (state vector, observations, I/O)  |
| `src_pdaf_generic/` | Generic user code for PDAF (call-backs, parameters, parallelization) |

The input files (initial ensemble, observations, initial truth)
are in `../../inputs/`.

## Running

The program has to be started in this directory (the input paths
are relative). It writes its output files into the current
directory.

```bash
# LESTKF with 9 ensemble members, assimilating observation type A
mpiexec -n 9 python main.py -dim_ens 9 -filtertype 7

# ESTKF
mpiexec -n 9 python main.py -dim_ens 9 -filtertype 6

# Assimilate observation type B instead of A
mpiexec -n 9 python main.py -dim_ens 9 -filtertype 7 -assim_A F -assim_B T

# Model run without data assimilation
python main.py -use_pdaf F
```

The options are the same as for the Fortran tutorial (see
`src_pdaf_generic/init_pdaf_parse.py` and `src_pdaf/parsing_pdaf.py`),
e.g. `-cradius`, `-locweight`, `-forget`, `-type_ens_init`,
`-write_ens T`, `-write_var T`, `-nsteps`, `-screen`.

The outputs `stateA_stepXX_ana.txt` etc. of the cases above agree
with the reference outputs of the Fortran tutorial in
`tutorial/verification/ensemble_online_*` to round-off
(differences < 1e-13).

## Requirements

* pyPDAF with the PDAF3 interface including `pyPDAF.init_parallel`
  and `pyPDAF.PDAFomi.diag_diffstats`
* numpy, mpi4py
* netCDF4 - only for generating/reading synthetic observations
  (`-filtertype 100`, `-twin_experiment T`) and for the ensemble
  initialization from a covariance matrix file (`-type_ens_init 3/4`)

## Differences to the Fortran version

* Command line options are parsed by `src_pdaf_generic/parse_pdaf.py`,
  which takes the role of `PDAF_parse`.
* The preprocessor flag `-DUSE_PDAF` is replaced by the variable
  `model_mod.use_pdaf` (option `-use_pdaf`).
* Fortran modules are Python modules. Variables are accessed as
  module attributes (e.g. `apm.dim_ens`). `model_pdaf_mod` forwards
  the model variables from `model_mod`.
* The 2D fields have the shape `(ny, nx)`. As in Fortran, the
  state vector stores them column-wise (`ravel(order='F')`), so that
  the state vectors are identical to the Fortran version.
* Field IDs in `statevector_pdaf_mod` start from 0 (Python list
  indices); index arrays given to PDAF (`id_obs_p`, local state
  indices) start from 1.
* In pyPDAF, the observation types are allocated inside PDAF-OMI
  (`pyPDAF.PDAFomi.init`) and addressed by the index `i_obs` instead
  of the module variable `thisobs`.
* pyPDAF does not provide `PDAFlocal_set_coords_p`,
  `PDAFlocal_set_domain` and `PDAFomi_get_dim_obs_l`. Instead,
  `init_dim_l_cb_pdaf` calls `PDAFlocal.set_indices`, and the
  observation modules use `PDAFomi.init_dim_obs_l_iso` with the
  coordinates from `coords_p`. For covariance localization (LEnKF,
  EnSRF/EAKF) `PDAFomi.set_localize_covar_iso` is used.
* The netCDF operations for synthetic observations and the
  covariance matrix, which are commented out in the Fortran version,
  are implemented using netCDF4.
