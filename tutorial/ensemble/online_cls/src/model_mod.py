"""Module for 2D tutorial model

This module provides variables for the
2-dimensional tutorial model.

The variable `use_pdaf` takes the role of the preprocessor
flag `-DUSE_PDAF` of the Fortran tutorial. If it is False,
the model runs without data assimilation (and without
importing pyPDAF).

__Revision history:__
* 2026-11 - Python version of the PDAF tutorial code (ensemble/online)
* Later revisions - see repository log
"""
import numpy as np

# *** Switch for coupling with PDAF (corresponds to -DUSE_PDAF) ***
use_pdaf: bool = True

# *** Variables specific for 2D tutorial model ***

nx: int = 0                                # Size of 2D grid in x-direction
ny: int = 0                                # Size of 2D grid in y-direction
total_steps: int = 0                       # Total number of time steps
fieldA: np.ndarray = np.zeros((0, 0))      # Model field A, shape (ny, nx)
fieldB: np.ndarray = np.zeros((0, 0))      # Model field B, shape (ny, nx)
coords_x: np.ndarray = np.zeros(0)         # Coordinates in x-direction
coords_y: np.ndarray = np.zeros(0)         # Coordinates in y-direction
