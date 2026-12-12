# pyPDAF tutorial: online mode with a 2D model with 2 fields (PDAF 3.2 functions)

This directory is a variant of `../online` that uses the
functions introduced with PDAF 3.2 for localization and observation
operators, exactly as the Fortran tutorial does:

| Purpose | `online` | this variant |
|---|---|---|
| State coordinates and number of local domains | kept in the user code | `PDAFlocal.set_coords_p` (in `init_pdaf`) |
| Local state domain (in `init_dim_l_cb_pdaf`) | `PDAFlocal.set_indices` | `PDAFlocal.set_domain` (indices and coordinates) |
| Local observations (in `init_dim_obs_l_A/B`) | `PDAFomi.init_dim_obs_l_iso` with `coords_l` | `PDAFomi.get_dim_obs_l_iso` |
| Covariance localization (LEnKF, EnSRF/EAKF) | `PDAFomi.set_localize_covar_iso` with `coords_p` | `PDAFomi.set_localize_iso` |
| Observation operator | `PDAFomi.obs_op_gridpoint` | `PDAFomi.obs_op_select` with `PDAFomi.set_obs_op_type` |

Instead of the user routines `init_n_domains_cb_pdaf` and
`init_dim_l_cb_pdaf` one can also pass the generic routines
`pyPDAF.PDAFlocal.pdaf_init_n_domains_cb` and `pyPDAF.PDAFlocal.pdaf_init_dim_l_cb`
to `pyPDAF.assimilate`. This is done in the variant
`src_pdaf_generic_localcb/`, which is used with the option `-localcb T`
(see `src_pdaf_generic_localcb/assimilate_pdaf.py`).
Both variants give identical results.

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
| `src_pdaf_generic_localcb/` | Variant of `src_pdaf_generic/` using `PDAFlocal.pdaf_init_n_domains_cb` and `PDAFlocal.pdaf_init_dim_l_cb` (option `-localcb T`) |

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

# LESTKF using the generic localization call-backs of PDAF
# (src_pdaf_generic_localcb instead of src_pdaf_generic)
mpiexec -n 9 python main.py -dim_ens 9 -filtertype 7 -localcb T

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
  and `pyPDAF.PDAFomi.diag_diffstats`, built with PDAF 3.2
  (`PDAFlocal.set_coords_p`, `PDAFlocal.set_domain`,
  `PDAFomi.get_dim_obs_l_iso`, `PDAFomi.set_localize_iso`,
  `PDAFomi.obs_op_select`, `PDAFomi.set_obs_op_type`)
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
* The observation operator type is set with
  `PDAFomi.set_obs_op_type(i_obs, 1)` instead of
  `thisobs%obs_op_type = 1`.
* The generic interfaces `PDAFomi_get_dim_obs_l` and
  `PDAFomi_set_localize` are called by their specific names
  `PDAFomi.get_dim_obs_l_iso` and `PDAFomi.set_localize_iso`.
* The netCDF operations for synthetic observations and the
  covariance matrix, which are commented out in the Fortran version,
  are implemented using netCDF4.
