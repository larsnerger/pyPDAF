"""Postprocessing of model

The routine does the postprocessing of the model run. Here we simply
release the model arrays.

__Revision history:__
* 2026-12 - Python version of the PDAF tutorial code (ensemble/online_parallel)
* Later revisions - see repository log
"""
import numpy as np

import model_mod                # Model variables
import model_parallel_mod       # Model parallelization variables


def postprocess() -> None:
    """Finalize the model run"""

    # **********************
    # *** Finalization   ***
    # **********************

    # Release model arrays
    model_mod.fieldA_p = np.zeros((0, 0))
    model_mod.fieldB_p = np.zeros((0, 0))
    model_mod.coords_x_p = np.zeros(0)
    model_mod.coords_y_p = np.zeros(0)

    if model_mod.use_pdaf:
        # Finalize PDAF
        from finalize_pdaf import finalize_pdaf
        finalize_pdaf()

    if model_parallel_mod.myproc_world == 0:
        print('\n          +++++ PDAF tutorial model completed +++++')
