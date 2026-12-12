"""Set dimension of local model state

User-supplied call-back routine for PDAF.

Used in domain-localized filters

The routine is called during analysis step in the loop over all local
analysis domains. It sets the dimension of the local model state on the
current analysis domain and the indices to map between the full state
vector and the local state vector.

Note: In contrast to the Fortran version, which provides the coordinates
of the local analysis domain with PDAFlocal_set_domain, pyPDAF uses
PDAFlocal.set_indices to set only the index array. The coordinates of
the local analysis domain are then provided in the observation modules
in the call to PDAFomi.init_dim_obs_l_iso (see init_dim_obs_l_A/B).

__Revision history:__
* 2026-11 - Python version of the PDAF tutorial code (ensemble/online)
* Later revisions - see repository log
"""
import numpy as np
import pyPDAF

import assim_pdaf_mod as apm         # Variables for assimilation


def init_dim_l_cb_pdaf(step: int, domain_p: int, dim_l: int) -> int:
    """Initialize local state dimension and index array

    Parameters
    ----------
    step : int
        Current time step
    domain_p : int
        Current local analysis domain (starting from 1)
    dim_l : int
        Local state dimension (not initialized on input)

    Returns
    -------
    dim_l : int
        Local state dimension
    """

    # *******************************************************************
    # *** Generic simplified code variant                             ***
    # ***                                                             ***
    # *** Here we use the map array local_map to set the index array  ***
    # *** for the localization. This variant works in all cases where ***
    # *** the offsets in the local state vector are the same relative ***
    # *** to domain_p for each local analysis domain.                 ***
    # *******************************************************************

    # *** Initialize local state dimension ***

    dim_l = len(apm.local_map)


    # *** Initialize array of indices of the local state ***
    # *** vector elements in the global state vector.    ***
    # *** We use the mapping vector local_map.           ***
    # *** (The indices start from 1 as in Fortran)       ***

    id_lstate_in_pstate = np.asarray(domain_p + apm.local_map, dtype=np.intc)


    # *** Provide information on local analysis domain to PDAF ***

    # Provide the index vector to PDAF
    pyPDAF.PDAFlocal.set_indices(dim_l, id_lstate_in_pstate)

    return dim_l
