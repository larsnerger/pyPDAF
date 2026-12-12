"""Get vector of synthetic observations from PDAF

User-supplied call-back routine for PDAF.

The routine is called when synthetic observations are generated with
PDAF. With the call, the user is provided with a generated observation
vector. This can then e.g. be written to a file using write_syn_obs.

The routine is called by all filter processes.

The routine is generic, but has to be part of the user code
because it is a call-back routine for PDAF.

__Revision history:__
* 2026-11 - Python version of the PDAF tutorial code (ensemble/online)
* Later revisions - see repository log
"""
import numpy as np

import synobs_pdaf_mod


def get_obs_cb_pdaf(step: int, dim_obs: int, observation: np.ndarray) -> np.ndarray:
    """Store a vector of synthetic observations

    Parameters
    ----------
    step : int
        Current time step
    dim_obs : int
        Dimension of obs. vector
    observation : ndarray
        Observation vector

    Returns
    -------
    observation : ndarray
        Observation vector (unchanged)
    """

    # *************************
    # *** store observation ***
    # *************************

    # Note 'file_synobs' is set in the observation module when
    # initializing the output file

    synobs_pdaf_mod.write_syn_obs(step, synobs_pdaf_mod.file_synobs,
                                  dim_obs, observation, 1)

    return observation
