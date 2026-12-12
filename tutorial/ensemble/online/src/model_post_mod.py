"""Postprocessing of model

The routine does the postprocessing of the model run. Here we simply
release the model arrays.

__Revision history:__
* 2026-11 - Python version of the PDAF tutorial code (ensemble/online)
* Later revisions - see repository log
"""
import numpy as np

import model_mod                # Model variables


def postprocess() -> None:
    """Finalize the model run"""

    # **********************
    # *** Finalization   ***
    # **********************

    # Release model arrays
    model_mod.fieldA = np.zeros((0, 0))
    model_mod.fieldB = np.zeros((0, 0))
    model_mod.coords_x = np.zeros(0)
    model_mod.coords_y = np.zeros(0)

    if model_mod.use_pdaf:
        # Finalize PDAF
        from finalize_pdaf import finalize_pdaf
        finalize_pdaf()

    print('\n          +++++ PDAF tutorial model completed +++++')
