# pyPDAF tutorial: online mode with a 2D model with 2 fields - class-based PDAF code with unchanged model

This directory contains a class-based variant of `../online` in which
the model is kept exactly as in `../online`. This follows the
PDAF approach for the online coupling: the model code is not changed,
except for inserting calls to the PDAF interface routines
(`init_parallel_pdaf`, `init_pdaf`, `assimilate_pdaf`, `finalize_pdaf`).
The user code for PDAF is class-based as in `../offline_cls`.

The functionality, the command line options, and the outputs are
identical to `online`.

## File structure

| Directory           | Content                                                              |
|---------------------|----------------------------------------------------------------------|
| `main.py`           | Main program - identical to `online`                                 |
| `src/`              | The model - identical to `online` (module variables)                 |
| `src_pdaf/`         | Case-specific user code for PDAF (class-based)                       |
| `src_pdaf_generic/` | Generic user code for PDAF (class-based)                             |

The model calls the PDAF interface routines without arguments and
does not use their return values, as in the Fortran tutorial:

```python
init_parallel_pdaf(1)      # main.py
init_pdaf()                # model_init_mod.initialize()
assimilate_pdaf()          # model_step_mod.stepping(), each time step
finalize_pdaf()            # model_post_mod.postprocess()
```

Thus the PDAF side has to keep its objects itself. This is done
with module variables at exactly three points:

| File                                     | Module variable | Content                                          |
|------------------------------------------|-----------------|--------------------------------------------------|
| `src_pdaf_generic/init_parallel_pdaf.py` | `pe`            | `Parallel` object, set by `init_parallel_pdaf`   |
| `src_pdaf/init_pdaf.py`                  | `das`           | `DASystem` object, set by `init_pdaf`            |
| `src_pdaf/model_pdaf_mod.py`             | `model`         | the model module `model_mod`                     |

`init_pdaf()` takes `pe` from `init_parallel_pdaf` and `model` from
`model_pdaf_mod`, creates all objects as in `offline_cls`, and
stores them in `das`. `assimilate_pdaf()` and `finalize_pdaf()` take
`das` from `init_pdaf`. All other routines get the objects they need
in their constructors, as in the other class-based variants.

### Using the model module as model object

`model_pdaf_mod` provides the model module itself as the model object
(`model = model_mod`). A module provides its variables as attributes,
so the methods of the PDAF classes access e.g. `self.model.nx` or
`self.model.fieldA` in the same way as with a model dataclass
(cf. the `ModelGrid` dataclass in `offline_cls`). Since the attributes are looked up at the
time of access, they always give the current values of the model.
For type hints, `ModelGrid` is a `typing.Protocol` that lists the
model variables used by the PDAF code; the module `model_mod`
fulfills it.

### Differences to `offline_cls`

* `main.py` and `src/`: copied from `online` (the model, no PDAF classes)
* `src_pdaf/model_pdaf_mod.py`: provides `model = model_mod` and the
  protocol `ModelGrid` instead of the dataclass `ModelGrid`
* `src_pdaf/init_pdaf.py`: `init_pdaf()` without arguments; stores the
  `DASystem` in the module variable `das`
* `src_pdaf_generic/init_parallel_pdaf.py`: stores the `Parallel` object
  in the module variable `pe`
* `src_pdaf_generic/assimilate_pdaf.py`, `finalize_pdaf.py`: without
  arguments; take the `DASystem` from `init_pdaf.das`
* `src_pdaf_generic/next_obs_cb_pdaf.py`: additional call-back for the
  online mode (`initialize_grid.py` of `offline_cls` is not needed)

All other files are identical to those in `offline_cls/src` and
`offline_cls/src_generic`.

## Running

The program has to be started in this directory (the input paths
are relative) and writes its output files into the current directory.

```bash
mpiexec -n 9 python main.py -dim_ens 9 -filtertype 7
mpiexec -n 9 python main.py -dim_ens 9 -filtertype 6
mpiexec -n 9 python main.py -dim_ens 9 -filtertype 7 -assim_A F -assim_B T
mpiexec -n 9 python main.py -dim_ens 9 -filtertype 7 -type_ens_init 2
python main.py -use_pdaf F       # Model run without data assimilation
```

The output files of these cases are bit-identical to those of
`online` and agree with the reference outputs of the Fortran
tutorial in `tutorial/verification/ensemble_online_*` to round-off
(differences < 1.2e-14).

## Requirements and differences to the Fortran version

See `../online/README.md`.
