"""Initialize model grid information

Routine to perform initialization of model dimensions
for offline coupled mode of PDAF.

Initialized are usually
* the size of the model grid in each direction
* the number of dimensions in the model grid
* the coordinates of the model grid points
* with parallelization: the process-local grid sizes
  and potentially the offset in the global grid

The information is used in different call-back routines, e.g. to
determine the size of the state vector and for localization.

Variant for using the tutorial 2D model in offline mode.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (ensemble/offline_parallel)
* Later revisions - see repository log
"""
import numpy as np
import pyPDAF

from parallel_pdaf_mod import Parallel   # Parallelization variables

# Specific for model
from model_pdaf_mod import ModelGrid     # Model grid variables


def initialize_grid(pe: Parallel) -> ModelGrid:
    """Initialize the model grid information

    Parameters
    ----------
    pe : Parallel
        Parallelization variables

    Returns
    -------
    grid : ModelGrid
        Model grid variables
    """

    grid = ModelGrid()

    # **********************
    # *** INITIALIZATION ***
    # **********************

    # *** Model specifications ***
    grid.nx = 36          # Extent of grid in x-direction
    grid.ny = 18          # Extent of grid in y-direction

    # *** Screen output ***
    if pe.myproc_ens == 0:
        print(' INITIALIZE MODEL INFORMATION FOR PDAF OFFLINE MODE')
        print('     MODEL: 2D-2fields tutorial model')
        print(f'          Grid size:{grid.nx:4d} x {grid.ny:4d}')

    # *** Initialize size of local nx for parallelization ***
    if pe.nproc_ens in (1, 2, 3, 4, 6, 9, 12, 18):
        # Split x-direction in chunks of equal size
        grid.nx_p = grid.nx // pe.nproc_ens
    else:
        print(' ERROR: Invalid number of processes', flush=True)
        pyPDAF.PDAF.abort(1)

    if pe.myproc_ens == 0 and pe.nproc_ens > 1:
        print(f'\n  -- Domain decomposition over{pe.nproc_ens:3d} Processs')
        print(f'  -- local domain sizes (nx_p x ny): {grid.nx_p:3d} x{grid.ny:3d}')

    # Set offset of process-local grid in global grid
    grid.offset_x_p = grid.nx_p * pe.myproc_ens


    # *************************************
    # *** Initialize coordinates        ***
    # *************************************

    # The model coordinates are here the grid point indices
    # stored as real values (starting at 1 as in Fortran)

    # Account for decomposition in x-direction
    grid.coords_x_p = np.arange(grid.offset_x_p + 1, grid.offset_x_p + grid.nx_p + 1,
                                dtype=float)
    grid.coords_y_p = np.arange(1, grid.ny + 1, dtype=float)

    return grid
