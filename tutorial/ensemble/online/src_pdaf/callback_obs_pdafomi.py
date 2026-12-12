"""callback_obs_pdafomi

This file provides interface routines between the call-back routines
of PDAF and the observation-specific routines in PDAF-OMI. This structure
collects all calls to observation-specific routines in this single file
to make it easier to find the routines that need to be adapted.

The routines here are mainly pure pass-through routines. Thus they
simply call one of the routines from PDAF-OMI. Partly some additional
variable is required, e.g. to specify the offset of an observation
in the observation vector containing all observation types. These
cases are described in the routines.

**Adding an observation type:**
  When adding an observation type, one has to add one module
  obs_OBSTYPE_pdafomi (e.g. based on obs_A_pdafomi.py) and
  increase N_OBSTYPES in init_pdaf.py.
  In addition one has to add a call to the different routines included
  in this file. It is recommended to keep the order of the calls
  consistent over all files.

__Revision history:__
* 2026-11 - Python version of the PDAF tutorial code (ensemble/online)
* Later revisions - see repository log
"""
import numpy as np

# Include functions for different observations
import obs_A_pdafomi
import obs_B_pdafomi


def init_dim_obs_pdafomi(step: int, dim_obs: int) -> int:
    """Call-back routine for init_dim_obs

    This routine calls the observation-specific
    routines init_dim_obs_OBSTYPE.

    Parameters
    ----------
    step : int
        Current time step
    dim_obs : int
        Dimension of full observation vector (not initialized on input)

    Returns
    -------
    dim_obs : int
        Dimension of full observation vector
    """

    # *********************************************
    # *** Initialize full observation dimension ***
    # *********************************************

    # Initialize number of observations
    dim_obs = 0

    # Call observation-specific routines
    # The routines are independent, so it is not relevant
    # in which order they are called

    if obs_A_pdafomi.assim_A:
        dim_obs_type = obs_A_pdafomi.init_dim_obs_A(step, 0)
        dim_obs = dim_obs + dim_obs_type
    if obs_B_pdafomi.assim_B:
        dim_obs_type = obs_B_pdafomi.init_dim_obs_B(step, 0)
        dim_obs = dim_obs + dim_obs_type

    return dim_obs


def obs_op_pdafomi(step: int, dim_p: int, dim_obs: int,
                   state_p: np.ndarray, ostate: np.ndarray) -> np.ndarray:
    """Call-back routine for obs_op

    This routine calls the observation-specific
    routines obs_op_OBSTYPE.

    Parameters
    ----------
    step : int
        Current time step
    dim_p : int
        Process-local state dimension
    dim_obs : int
        Dimension of full observed state
    state_p : ndarray
        Process-local model state
    ostate : ndarray
        Full observed state

    Returns
    -------
    ostate : ndarray
        Full observed state
    """

    # ******************************************************
    # *** Apply observation operator H on a state vector ***
    # ******************************************************

    # The order of these calls is not relevant as the setup
    # of the overall observation vector is defined by the
    # order of the calls in init_dim_obs_pdafomi

    ostate = obs_A_pdafomi.obs_op_A(dim_p, dim_obs, state_p, ostate)
    ostate = obs_B_pdafomi.obs_op_B(dim_p, dim_obs, state_p, ostate)

    return ostate


def init_dim_obs_l_pdafomi(domain_p: int, step: int, dim_obs: int,
                           dim_obs_l: int) -> int:
    """Call-back routine for init_dim_obs_l

    This routine calls the observation-specific
    routines init_dim_obs_l_OBSTYPE.

    Parameters
    ----------
    domain_p : int
        Index of current local analysis domain
    step : int
        Current time step
    dim_obs : int
        Full dimension of observation vector
    dim_obs_l : int
        Local dimension of observation vector (not initialized on input)

    Returns
    -------
    dim_obs_l : int
        Local dimension of observation vector
    """

    # **********************************************
    # *** Initialize local observation dimension ***
    # **********************************************

    # Call init_dim_obs_l specific for each observation.
    # Each call adds the number of local observations of its
    # type to dim_obs_l.

    dim_obs_l = 0
    dim_obs_l = obs_A_pdafomi.init_dim_obs_l_A(domain_p, step, dim_obs, dim_obs_l)
    dim_obs_l = obs_B_pdafomi.init_dim_obs_l_B(domain_p, step, dim_obs, dim_obs_l)

    return dim_obs_l
