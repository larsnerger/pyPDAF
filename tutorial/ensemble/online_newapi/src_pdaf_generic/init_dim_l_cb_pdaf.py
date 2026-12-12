"""Set dimension of local model state

User-supplied call-back routine for PDAF.

Used in domain-localized filters

The routine is called during analysis step in the loop over all local
analysis domains. It sets the dimension of the local model state on the
current analysis domain, its coordinates and the indices to map between
the full state vector and the local state vector.

This routine can be replaced by the generic routine
pyPDAF.PDAFlocal.pdaf_init_dim_l_cb, which uses the coordinates
set by PDAFlocal.set_coords_p in init_pdaf (see assimilate_pdaf.py).

__Revision history:__
* 2026-11 - Python version of the PDAF tutorial code (ensemble/online)
* Later revisions - see repository log
"""
import numpy as np
import pyPDAF

import assim_pdaf_mod as apm         # Variables for assimilation


def init_dim_l_cb_pdaf(step: int, domain_p: int, dim_l: int) -> int:
    """Initialize local state dimension, index array and coordinates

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


    # *** Initialize coordinates of local domain ***

    coords_l = np.ascontiguousarray(apm.coords_p[0:apm.n_dim, domain_p - 1])


    # *** Provide information on local analysis domain to PDAF ***

    # Provide the index vector and coordinates to PDAF
    pyPDAF.PDAFlocal.set_domain(dim_l, id_lstate_in_pstate, apm.n_dim, coords_l)

    return dim_l
