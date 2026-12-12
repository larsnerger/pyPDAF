# pyPDAF tutorial: offline mode with a domain-decomposed 2D model - class-based variant

This directory contains a variant of `../offline_cls` in which the
state vector is distributed over the MPI processes by a domain
decomposition, as in the Fortran tutorial
`tutorial/ensemble/offline_parallel` of PDAF. The analysis step is
computed in parallel by all processes, each handling its sub-domain of
the model grid.

The version with module variables (as in `../offline`) is `../offline_parallel`.

The structure, the classes, and the program flow are the same as in
`offline_cls` (see `../offline_cls/README.md`):

```python
pe   = init_parallel_pdaf(1)     # Parallel
grid = initialize_grid(pe)       # ModelGrid, now with the domain decomposition
das  = init_pdaf(pe, grid)       # DASystem
assimilate_pdaf(das)
finalize_pdaf(das)
```

## Domain decomposition

In the offline mode all processes form a single model task, which also
computes the analysis (`COMM_ens = COMM_model = COMM_assim`).
`initialize_grid` decomposes the model grid (36 x 18) in the x-direction
into `nproc_ens` sub-domains of equal size `nx_p = nx / nproc_ens`. As in
the Fortran tutorial, the number of processes can be 1, 2, 3, 4, 6, 9,
12, or 18. Each process handles the process-local state vector of its
sub-domain (`dim_state_p = 2 * nx_p * ny`).

### Differences to `offline_cls`

These are the same files that differ between the Fortran tutorials
`offline` and `offline_parallel`:

* `src/model_pdaf_mod.py`: the variables `nx_p` and `offset_x_p` of the
  dataclass `ModelGrid` are activated
* `src/initialize_grid.py`: sets `nx_p` and `offset_x_p` and the
  process-local coordinates `coords_x_p`
* `src/statevector_pdaf_mod.py`: field dimension `nx_p * ny`
* `src/io_pdaf_mod.py`: each process reads its sub-domain from the
  ensemble, state, and covariance files; `write_field_pdaf` gathers the
  global field on process 0 of `COMM_assim`. (The Fortran tutorial
  contains the reading of the covariance file only as commented code;
  here it is implemented with a netCDF slice in the x-direction.)
  The file is identical to `../online_parallel_cls/src_pdaf/io_pdaf_mod.py`.
* `src/obs_A_pdafomi.py`, `obs_B_pdafomi.py`: each process uses the
  observations on its sub-domain (indices relative to the process-local
  state vector, global coordinates); `PDAFomi.gather_obs` assembles the
  full observation vector

`src/init_pdaf.py` needs no change, because `coords_p` is already
computed from the process-local coordinates `coords_x_p`, `coords_y_p`.
All other files are identical to those in `offline_cls`.

## Running

The program has to be started in this directory (the input paths
are relative) and writes its output files into the current directory.
The Fortran tests use these numbers of processes:

```bash
mpiexec -n 4  python main.py -dim_ens 9 -filtertype 7 -write_ens T
mpiexec -n 12 python main.py -dim_ens 9 -filtertype 6 -write_ens T
mpiexec -n 4  python main.py -dim_ens 9 -filtertype 7 -assim_A F -assim_B T -write_ens T
mpiexec -n 4  python main.py -dim_ens 9 -filtertype 7 -type_ens_init 2 -write_ens T
```

With conda-forge's MPICH on macOS, set `FI_PROVIDER=tcp` (see
`install_pypdaf_manually.txt`). If pyPDAF is built with OpenMP, set
`OMP_NUM_THREADS` (e.g. to 1).

### Sub-domains without observations

For the global filters (e.g. ESTKF) PDAF calls the observation operator
with the process-local observations. With 12 processes (`nx_p = 3`),
four of the sub-domains have no observations of type A
(`dim_obs_p = 0`). This requires pyPDAF.mine from 2026-12-11 or later:
before, the call-back interface of pyPDAF (`pdaf_c_cb_interface.pyx`)
failed for arrays of length 0 with
`ValueError: Invalid shape in axis 0: 0`.

## Verification

The output files (2026-12-11):

* LESTKF with 4 and 9 processes, with observation type B,
  `-type_ens_init 2` and `4`, and `-write_var T` (6 processes):
  bit-identical to `offline_cls` (1 process)
* ESTKF with 4, 6, and 12 processes: agrees with `offline_cls` to 2.9e-15
  (the global sums of the analysis are computed in a different order)
* compared with the reference outputs of the Fortran tutorial in
  `tutorial/verification/ensemble_offline_*`: differences < 2.6e-15

## Requirements and differences to the Fortran version

See `../online/README.md`.
