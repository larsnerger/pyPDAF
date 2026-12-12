"""Module to declare model variables for offline coupling

For the offline coupled mode of PDAF, this module declares
the class ModelGrid holding model-related variables for offline
coupled DA. While for online coupling the variables would be
imported from model modules, we have to declare the variables
explicitly for the offline coupling. They are initialized in
initialize_grid.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (ensemble/offline_parallel)
* Later revisions - see repository log
"""
from dataclasses import dataclass, field

import numpy as np


@dataclass
class ModelGrid:
    """Model grid variables

    An instance is created by initialize_grid and passed to
    all objects that need the model grid information.
    """

    # *** Declare variables specific for 2D tutorial model ***

    nx: int = 0                                  # Size of 2D grid in x-direction
    ny: int = 0                                  # Size of 2D grid in y-direction
    coords_x_p: np.ndarray = field(default_factory=lambda: np.zeros(0))  # Process-local coordinates in x-direction
    coords_y_p: np.ndarray = field(default_factory=lambda: np.zeros(0))  # Process-local coordinates in y-direction

    # Particular variables used with MPI parallelization
    nx_p: int = 0                                # Process-local size in x-direction
    offset_x_p: int = 0                          # Offset of sub-domain in global grid


    # *** Additional variables ***

    # One might like to declare here additional variables relating
    # to the model fields or model grid only used for DA.
