# pyPDAF tutorial: offline mode with a 2D model with 2 fields - class-based variant

This directory contains a class-based variant of `../offline`,
the Python version of the PDAF tutorial `tutorial/ensemble/offline`
(PDAF V3.2). The functionality, the command line options, and the
outputs are identical to `offline`. The difference is that
the module-level variables are replaced by objects, and the call-back
routines for PDAF are methods of these objects (see also the class-based
example in `pyPDAF/example/offline`).

## File structure

The file structure of `offline` is kept, including the
separation into generic and case-specific code:

| Directory      | Content                                                                    |
|----------------|----------------------------------------------------------------------------|
| `main.py`      | Main program (in Fortran: `src_generic/main.F90`)                          |
| `src/`         | Case-specific user code for PDAF (grid, state vector, observations, I/O)  |
| `src_generic/` | Generic user code for PDAF (call-backs, parameters, parallelization)      |

Each file of `offline` has a counterpart with the same name:

| File                                  | `offline`                 | `offline_cls`                                   |
|---------------------------------------|-----------------------------------|---------------------------------------------------------|
| `src_generic/parallel_pdaf_mod.py`    | module variables                  | dataclass `Parallel`                                    |
| `src_generic/init_parallel_pdaf.py`   | sets `parallel_pdaf_mod`          | `init_parallel_pdaf()` returns a `Parallel` object      |
| `src_generic/assim_pdaf_mod.py`       | module variables                  | dataclass `AssimPDAF` (`PDAF_DA_*` stay module constants) |
| `src_generic/init_pdaf_parse.py`      | sets `assim_pdaf_mod`             | `init_pdaf_parse(apm)` sets the `AssimPDAF` object      |
| `src_generic/parse_pdaf.py`           | function `parse`                  | unchanged                                               |
| `src_generic/init_ens_cb_pdaf.py`     | call-back function                | class `InitEns`, method `init_ens_cb_pdaf`              |
| `src_generic/init_n_domains_cb_pdaf.py` | call-back function              | class `InitNDomains`, method `init_n_domains_cb_pdaf`   |
| `src_generic/init_dim_l_cb_pdaf.py`   | call-back function                | class `InitDimL`, method `init_dim_l_cb_pdaf`           |
| `src_generic/prepost_cb_pdaf.py`      | call-back function                | class `Prepost`, method `prepost_cb_pdaf`               |
| `src_generic/get_obs_cb_pdaf.py`      | call-back function                | class `GetObs`, method `get_obs_cb_pdaf`                |
| `src_generic/synobs_pdaf_mod.py`      | module functions                  | class `SynObs`                                          |
| `src_generic/assimilate_pdaf.py`      | imports call-back functions       | `assimilate_pdaf(das)` uses the methods of the objects in `das` |
| `src_generic/finalize_pdaf.py`        | function                          | `finalize_pdaf(das)`                                    |
| `src/model_pdaf_mod.py`               | module variables                  | dataclass `ModelGrid`                                   |
| `src/initialize_grid.py`              | sets `model_pdaf_mod`             | `initialize_grid(pe)` returns a `ModelGrid` object      |
| `src/statevector_pdaf_mod.py`         | module variables and functions    | class `StateVector` (`FieldIds`, `StateField` unchanged) |
| `src/io_pdaf_mod.py`                  | module variables and functions    | class `IOPDAF`                                          |
| `src/obs_A_pdafomi.py`, `obs_B_pdafomi.py` | `init_dim_obs_A`, `obs_op_A`, ... | classes `ObsA`, `ObsB` with methods `init_dim_obs`, `obs_op`, `init_dim_obs_l` |
| `src/callback_obs_pdafomi.py`         | call-back functions               | class `CallbackObs`, methods `init_dim_obs_pdafomi`, ... |
| `src/parsing_pdaf.py`                 | sets module variables             | `parsing_pdaf(apm, io, obs_A, obs_B)`                   |
| `src/init_pdaf.py`                    | sets module variables             | `init_pdaf(pe, grid)` creates the objects and returns a `DASystem` |

### Program flow

```python
pe   = init_parallel_pdaf(1)     # Parallel
grid = initialize_grid(pe)       # ModelGrid
das  = init_pdaf(pe, grid)       # DASystem: creates all objects, calls pyPDAF.init
assimilate_pdaf(das)             # pyPDAF.assim_offline(das.obs.init_dim_obs_pdafomi, ...)
finalize_pdaf(das)
```

`DASystem` (defined in `src/init_pdaf.py`, because it holds the
case-specific objects) collects all objects of the DA system:
`apm`, `pe`, `grid`, `sv`, `io`, `synobs`, `obs_A`, `obs_B`, and the
call-back objects `obs`, `init_ens`, `init_n_domains`, `init_dim_l`,
`prepost`, `get_obs`. Each object gets the other objects it needs in
its constructor, e.g. `ObsA(i_obs, apm, pe, sv, grid, synobs)`.

## Running

As for `offline`, the program has to be started in this
directory (the input paths are relative) and writes its output
files into the current directory.

```bash
python main.py -dim_ens 9 -filtertype 7 -write_ens T
python main.py -dim_ens 9 -filtertype 6 -write_ens T
python main.py -dim_ens 9 -filtertype 7 -assim_A F -assim_B T -write_ens T
python main.py -dim_ens 9 -filtertype 7 -type_ens_init 2 -write_ens T
```

The output files of these four cases are bit-identical to those of
`offline` and agree with the reference outputs of the Fortran
tutorial in `tutorial/verification/ensemble_offline_*` to round-off
(differences < 3e-15).

## Requirements and differences to the Fortran version

See `../online/README.md`.
