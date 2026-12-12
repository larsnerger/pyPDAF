"""Initialize model

Initialization routine for the simple 2D model.

The routine defines the size of the model grid and
reads the initial state from a file.

__Revision history:__
* 2026-11 - Python version of the PDAF tutorial code (ensemble/online)
* Later revisions - see repository log
"""
import os
import sys

import numpy as np

import model_mod                # Model variables
from model_io_mod import io_read_sngl


def initialize() -> None:
    """Initialize the model"""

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
    print(' INITIALIZE 2D TUTORIAL MODEL')
    print(f'          Grid size:{model_mod.nx:4d} x {model_mod.ny:4d}')
    print(f'          Time steps{model_mod.total_steps:4d}')
    print(f'          Read inputs from {path}')


    # *** allocate memory for fields and coordinates
    model_mod.fieldA = np.zeros((model_mod.ny, model_mod.nx))
    model_mod.fieldB = np.zeros((model_mod.ny, model_mod.nx))


    # *************************************
    # *** Read initial fields from file ***
    # *************************************

    io_read_sngl(os.path.join(path, 'trueA_initial.txt'), model_mod.fieldA)
    io_read_sngl(os.path.join(path, 'trueB_initial.txt'), model_mod.fieldB)


    # *************************************
    # *** Initialize coordinates        ***
    # *************************************

    # The model coordinates are the grid point indices
    # stored as real values (starting from 1 as in Fortran)

    model_mod.coords_x = np.arange(1, model_mod.nx + 1, dtype=float)
    model_mod.coords_y = np.arange(1, model_mod.ny + 1, dtype=float)

    if model_mod.use_pdaf:
        # Initialize PDAF
        from init_pdaf import init_pdaf
        init_pdaf()
