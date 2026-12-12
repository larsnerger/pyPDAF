"""Module to include variables from 2D model in online coupled mode

For the online coupled mode of PDAF, this module includes the
variables from the 2D tutorial model. For PDAF in its online coupling
it is the single point which directly links to the 2D-model. All other
routines import from this module. For the offline case the
variables are declared here and separately initialized.

In this variant, the model is kept unchanged: its variables are
module variables of model_mod. The objects of the PDAF user code get
the model module itself as their model object (`model` below).
Since a module provides its variables as attributes, the methods can
access e.g. `self.model.nx_p` or `self.model.fieldA_p` in the same way as
for a model object. The values are always the current values of the
model, because the attributes are looked up at the time of access.

ModelGrid describes the model variables used by the PDAF user code.
It is used for type hints in the files shared with the other
class-based variants (there ModelGrid is a dataclass or the model
class). The module model_mod fulfills this protocol.

The model is parallelized by a domain decomposition in the
x-direction. The fields and coordinates are those of the
process-local sub-domain.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (ensemble/online_parallel)
* Later revisions - see repository log
"""
from typing import Protocol

import numpy as np

import model_mod                     # Model variables


class ModelGrid(Protocol):
    """Model variables used by the PDAF user code"""
    nx: int                          # Size of 2D grid in x-direction
    ny: int                          # Size of 2D grid in y-direction
    nx_p: int                        # Process-local size in x-direction
    offset_x_p: int                  # Offset of sub-domain in global grid
    coords_x_p: np.ndarray           # Process-local coordinates in x-direction
    coords_y_p: np.ndarray           # Process-local coordinates in y-direction
    total_steps: int                 # Total number of time steps
    fieldA_p: np.ndarray             # Process-local model field A, shape (ny, nx_p)
    fieldB_p: np.ndarray             # Process-local model field B, shape (ny, nx_p)


# The model object used by the PDAF user code: the model module
model: ModelGrid = model_mod


# *** Additional variables ***

# One might like to declare here additional variables relating
# to the model fields or model grid only used for DA.
