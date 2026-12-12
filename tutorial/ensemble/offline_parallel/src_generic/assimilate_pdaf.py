"""Interface routine to call PDAF analysis step with offline coupling

For the offline coupled mode of PDAF this routine performs a
single analysis step. It calls the PDAF offline assimilation
routine pyPDAF.assim_offline (PDAF3_assim_offline).

In this routine, the real names of most of the
user-supplied routines for PDAF are specified (see below).

The routine is generic, but has to be part of the user code
because one might want to adapt the names of call-back routines.

__Revision history:__
* 2026-12 - Python version of the PDAF tutorial code (ensemble/offline)
* Later revisions - see repository log
"""
import pyPDAF

import assim_pdaf_mod as apm         # Variables for assimilation
import parallel_pdaf_mod as ppm      # Parallelization variables

# Call-back routines
# The functions are passed over to PDAF in the call to pyPDAF.assim_offline.
# This allows the user to specify the actual name of a routine.
# The PDAF-internal name of a subroutine can be different from the external name!

# Interface between model and PDAF, and prepoststep
from prepost_cb_pdaf import prepost_cb_pdaf            # User supplied pre/poststep routine
# Localization of state vector
from init_dim_l_cb_pdaf import init_dim_l_cb_pdaf      # Initialize state dimension for local analysis domain
from init_n_domains_cb_pdaf import init_n_domains_cb_pdaf  # Provide number of local analysis domains
# Interface to PDAF-OMI for local and global filters
from callback_obs_pdafomi import init_dim_obs_pdafomi  # Get dimension of full obs. vector for process-local domain
from callback_obs_pdafomi import obs_op_pdafomi        # Obs. operator for full obs. vector for process-local domain
from callback_obs_pdafomi import init_dim_obs_l_pdafomi  # Get dimension of obs. vector for local analysis domain
# Subroutine used for generating observations
from get_obs_cb_pdaf import get_obs_cb_pdaf            # Get vector of synthetic observations from PDAF


def assimilate_pdaf() -> None:
    """Call the PDAF offline assimilation routine"""

    # *********************************
    # *** Call assimilation routine ***
    # *********************************

    # +++ Note: The universal routine pyPDAF.assim_offline can be used to
    # +++ execute all filter methods. The specified routines for localization
    # +++ are only executed if a local filter is used. If one uses
    # +++ exclusively global filters or the LEnKF, EnsRF or EAKF, one can use
    # +++ the specific routine pyPDAF.PDAF3.assim_offline_global which does not
    # +++ include the arguments for localization. This would avoid to include
    # +++ routines that are never called for global filters.

    # Call universal PDAF3 ensemble assimilation routine
    if apm.filtertype != apm.PDAF_DA_GENOBS:
        status_pdaf = pyPDAF.assim_offline(init_dim_obs_pdafomi, obs_op_pdafomi,
                                           init_n_domains_cb_pdaf, init_dim_l_cb_pdaf,
                                           init_dim_obs_l_pdafomi,
                                           prepost_cb_pdaf)
    else:
        # Observation generation has its own OMI interface routine
        status_pdaf = pyPDAF.PDAF3.generate_obs_offline(init_dim_obs_pdafomi, obs_op_pdafomi,
                                                        get_obs_cb_pdaf,
                                                        prepost_cb_pdaf)


    # ************************
    # *** Check error flag ***
    # ************************

    if status_pdaf != 0:
        print(f'\n ERROR {status_pdaf:3d} in PDAF3_assim_offline - stopping! '
              f'(Process {ppm.myproc_ens:4d})\n', flush=True)
        pyPDAF.PDAF.abort(1)
