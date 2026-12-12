# pyPDAF tutorial: offline mode with a 2D model with 2 fields

This directory contains the Python version of the PDAF tutorial
`tutorial/ensemble/offline` (PDAF V3.2): a single analysis step
in offline-coupled mode for the 2D tutorial model with two fields
(`fieldA`, `fieldB`) on a 36 x 18 grid. The forecast ensemble is
read from files, the analysis is computed for the time step
`step_offline` (default 1, option `-step`), and the analysis
state and (optionally) the analysis ensemble are written to files.

The program runs serially (one process, `n_modeltasks = 1`).

## Directory structure

The files and routine names correspond one-to-one to the Fortran
tutorial, so that both versions can be compared directly.

| Directory      | Content                                                                    |
|----------------|----------------------------------------------------------------------------|
| `main.py`      | Main program (in Fortran: `src_generic/main.F90`)                          |
| `src/`         | Case-specific user code for PDAF (grid, state vector, observations, I/O)  |
| `src_generic/` | Generic user code for PDAF (call-backs, parameters, parallelization)      |

The input files (forecast ensemble, observations) are shared with
`online` and are in `../../inputs/`.

### Files shared with `online`

As documented in `tutorial/ensemble/files.xlsx` of PDAF, most
files are identical in the serial offline and online tutorials.
The following files are copied unchanged from `online`:

* `src_generic/`: `assim_pdaf_mod.py`, `finalize_pdaf.py`,
  `get_obs_cb_pdaf.py`, `init_dim_l_cb_pdaf.py`, `init_ens_cb_pdaf.py`,
  `init_n_domains_cb_pdaf.py`, `init_pdaf_parse.py`,
  `parallel_pdaf_mod.py`, `parse_pdaf.py`, `prepost_cb_pdaf.py`,
  `synobs_pdaf_mod.py`
* `src/`: `callback_obs_pdafomi.py`, `io_pdaf_mod.py`,
  `obs_A_pdafomi.py`, `obs_B_pdafomi.py`, `parsing_pdaf.py`,
  `statevector_pdaf_mod.py`

Specific for the offline mode are:

* `main.py` - offline main program
* `src/initialize_grid.py` - grid size and coordinates (replaces the model)
* `src/model_pdaf_mod.py` - declares `nx`, `ny`, `coords_x_p`, `coords_y_p`
  instead of importing them from the model
* `src/init_pdaf.py` - sets `step_offline`, no `init_forecast` and IAU
* `src_generic/assimilate_pdaf.py` - calls `pyPDAF.assim_offline` /
  `pyPDAF.PDAF3.generate_obs_offline`
* `src_generic/init_parallel_pdaf.py` - offline parallelization
  (`pyPDAF.init_parallel` with `online_coupling=0`)

The online-only call-backs `coll_state_cb_pdaf`, `dist_state_cb_pdaf`
and `next_obs_cb_pdaf` are not needed.

## Running

The program has to be started in this directory (the input paths
are relative). It writes its output files into the current
directory.

```bash
# LESTKF with 9 ensemble members, assimilating observation type A
python main.py -dim_ens 9 -filtertype 7 -write_ens T

# ESTKF
python main.py -dim_ens 9 -filtertype 6 -write_ens T

# Assimilate observation type B instead of A
python main.py -dim_ens 9 -filtertype 7 -assim_A F -assim_B T -write_ens T

# Read ensemble files and use the central state from model files (-type_ens_init 2)
python main.py -dim_ens 9 -filtertype 7 -type_ens_init 2 -write_ens T
```

The options are the same as for the Fortran tutorial (see
`src_generic/init_pdaf_parse.py` and `src/parsing_pdaf.py`).

The outputs `stateA_step01_ana.txt`, `ensA_01_step01_ana.txt` etc. of
the four cases above agree with the reference outputs of the Fortran
tutorial in `tutorial/verification/ensemble_offline_*` to round-off
(differences < 3e-15).

## Requirements and differences to the Fortran version

See `../online/README.md`. All notes given there also apply
to this offline version.
