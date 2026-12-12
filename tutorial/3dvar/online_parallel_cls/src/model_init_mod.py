"""Initialize model

Initialization routine for the simple parallelized 2D model.

The routine defines the size of the model grid, the domain
decomposition in the x-direction, and reads the initial state
from a file.

__Revision history:__
* 2026-12 - Python version of the PDAF tutorial code (ensemble/online_parallel)
* Later revisions - see repository log
"""
import os
import sys

import numpy as np

import model_mod                # Model variables
import model_parallel_mod       # Model parallelization variables
from model_parallel_mod import abort_parallel
from model_io_mod import io_read_sngl


def initialize() -> None:
    """Initialize the model"""

    # Model parallelization variables
    myproc_world = model_parallel_mod.myproc_world
    myproc_2Dmodel = model_parallel_mod.myproc_2Dmodel
    nproc_2Dmodel = model_parallel_mod.nproc_2Dmodel

    # **********************
    # *** INITIALIZATION ***
    # **********************

    # *** Model specifications ***
    model_mod.nx = 36                        # Extent of grid in x-direction
    model_mod.ny = 18                        # Extent of grid in y-direction
    model_mod.total_steps = 20               # Number of time steps to perform
    path = os.path.join('..', '..', 'inputs')   # Path to input files


    # *** Parse command line arguments ***

    args = sys.argv[1:]
    for str1, str2 in zip(args[:-1], args[1:]):
        # Number of time steps
        if str1 == '-nsteps':
            model_mod.total_steps = int(str2)
        # Path for input files
        if str1 == '-path':
            path = str2

    # *** Screen output ***
    if myproc_world == 0:
        print(' INITIALIZE PARALLELIZED 2D TUTORIAL MODEL')
        print(f'          Global grid size:{model_mod.nx:4d} x {model_mod.ny:4d}')
        print(f'          Time steps{model_mod.total_steps:4d}')
        print(f'          Read inputs from {path}')


    # *** Initialize size of local nx for parallelization ***
    if nproc_2Dmodel in (1, 2, 3, 4, 6, 9, 12, 18):
        # Split x-direction in chunks of equal size
        model_mod.nx_p = model_mod.nx // nproc_2Dmodel
    else:
        print(' ERROR: Invalid number of processes', flush=True)
        abort_parallel()

    if myproc_world == 0 and nproc_2Dmodel > 1:
        print(f'\n  -- Domain decomposition over{nproc_2Dmodel:3d} Processs')
        print(f'  -- local domain sizes (nx_p x ny): {model_mod.nx_p:3d} x{model_mod.ny:3d}')

    # Set offset of process-local grid in global grid
    model_mod.offset_x_p = model_mod.nx_p * myproc_2Dmodel

    # allocate memory for process-local part of fields
    model_mod.fieldA_p = np.zeros((model_mod.ny, model_mod.nx_p))
    model_mod.fieldB_p = np.zeros((model_mod.ny, model_mod.nx_p))


    # *************************************
    # *** Read initial fields from file ***
    # *************************************

    io_read_sngl(os.path.join(path, 'trueA_initial.txt'), model_mod.fieldA_p)
    io_read_sngl(os.path.join(path, 'trueB_initial.txt'), model_mod.fieldB_p)


    # *************************************
    # *** Initialize coordinates        ***
    # *************************************

    # The model coordinates are the grid point indices
    # stored as real values (starting from 1 as in Fortran)

    # Account for decomposition in x-direction
    model_mod.coords_x_p = np.arange(model_mod.offset_x_p + 1,
                                     model_mod.offset_x_p + model_mod.nx_p + 1, dtype=float)

    # We don't use decomposition in y-direction
    model_mod.coords_y_p = np.arange(1, model_mod.ny + 1, dtype=float)

    if model_mod.use_pdaf:
        # Initialize PDAF
        from init_pdaf import init_pdaf
        init_pdaf()
