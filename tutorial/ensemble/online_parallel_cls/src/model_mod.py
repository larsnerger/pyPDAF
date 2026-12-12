"""Module for 2D tutorial model

This module provides variables for the
2-dimensional tutorial model. The model is parallelized
by a domain decomposition in the x-direction. The fields
and coordinates are those of the process-local sub-domain.

The variable `use_pdaf` takes the role of the preprocessor
flag `-DUSE_PDAF` of the Fortran tutorial. If it is False,
the model runs without data assimilation (and without
importing pyPDAF).

__Revision history:__
* 2026-12 - Python version of the PDAF tutorial code (ensemble/online_parallel)
* Later revisions - see repository log
"""
import numpy as np

# *** Switch for coupling with PDAF (corresponds to -DUSE_PDAF) ***
use_pdaf: bool = True

# *** Variables specific for 2D tutorial model ***

nx: int = 0                                # Size of 2D grid in x-direction
ny: int = 0                                # Size of 2D grid in y-direction
total_steps: int = 0                       # Total number of time steps
fieldA_p: np.ndarray = np.zeros((0, 0))    # Process-local part of model field A, shape (ny, nx_p)
fieldB_p: np.ndarray = np.zeros((0, 0))    # Process-local part of model field B, shape (ny, nx_p)
coords_x_p: np.ndarray = np.zeros(0)       # Process-local coordinates in x-direction
coords_y_p: np.ndarray = np.zeros(0)       # Process-local coordinates in y-direction

nx_p: int = 0                              # Process-local size in x-direction
offset_x_p: int = 0                        # Offset of sub-domain in global grid
