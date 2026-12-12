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
* 2026-12 - Python version of the PDAF tutorial code (ensemble/offline_parallel)
* Later revisions - see repository log
"""
import numpy as np
import pyPDAF

import parallel_pdaf_mod as ppm      # Parallelization variables

# Specific for model
import model_pdaf_mod as model       # Model grid variables


def initialize_grid() -> None:
    """Initialize the model grid information"""

    # **********************
    # *** INITIALIZATION ***
    # **********************

    # *** Model specifications ***
    model.nx = 36          # Extent of grid in x-direction
    model.ny = 18          # Extent of grid in y-direction

    # *** Screen output ***
    if ppm.myproc_ens == 0:
        print(' INITIALIZE MODEL INFORMATION FOR PDAF OFFLINE MODE')
        print('     MODEL: 2D-2fields tutorial model')
        print(f'          Grid size:{model.nx:4d} x {model.ny:4d}')

    # *** Initialize size of local nx for parallelization ***
    if ppm.nproc_ens in (1, 2, 3, 4, 6, 9, 12, 18):
        # Split x-direction in chunks of equal size
        model.nx_p = model.nx // ppm.nproc_ens
    else:
        print(' ERROR: Invalid number of processes', flush=True)
        pyPDAF.PDAF.abort(1)

    if ppm.myproc_ens == 0 and ppm.nproc_ens > 1:
        print(f'\n  -- Domain decomposition over{ppm.nproc_ens:3d} Processs')
        print(f'  -- local domain sizes (nx_p x ny): {model.nx_p:3d} x{model.ny:3d}')

    # Set offset of process-local grid in global grid
    model.offset_x_p = model.nx_p * ppm.myproc_ens


    # *************************************
    # *** Initialize coordinates        ***
    # *************************************

    # The model coordinates are here the grid point indices
    # stored as real values (starting at 1 as in Fortran)

    # Account for decomposition in x-direction
    model.coords_x_p = np.arange(model.offset_x_p + 1, model.offset_x_p + model.nx_p + 1,
                                 dtype=float)
    model.coords_y_p = np.arange(1, model.ny + 1, dtype=float)
