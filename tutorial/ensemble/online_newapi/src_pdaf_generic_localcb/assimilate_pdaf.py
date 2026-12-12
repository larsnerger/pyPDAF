"""Interface routine to call PDAF analysis step in fully-parallel online mode

For the online coupled mode of PDAF this routine is called during
the model integrations at each time step. It calls the PDAF assimilation
routine pyPDAF.assimilate (PDAF3_assimilate), which checks whether operations
are to be done during the forecast phase (e.g. IAU) and whether the
forecast phase is completed. If so, the analysis step is computed inside PDAF.

In this routine, the real names of most of the
user-supplied routines for PDAF are specified (see below).

The routine is generic, but has to be part of the user code
because one might want to adapt the names of call-back routines.

In this variant, the generic call-back routines
pyPDAF.PDAFlocal.pdaf_init_n_domains_cb and pyPDAF.PDAFlocal.pdaf_init_dim_l_cb
provided by PDAF are used for the localization of the state vector
instead of the user routines init_n_domains_cb_pdaf and
init_dim_l_cb_pdaf. They use the number of local analysis domains
and the coordinates provided by PDAFlocal.set_coords_p in init_pdaf.

__Revision history:__
* 2026-11 - Python version of the PDAF tutorial code (ensemble/online)
* 2026-12 - Variant using PDAFlocal.pdaf_init_n_domains_cb/pdaf_init_dim_l_cb
* Later revisions - see repository log
"""
import pyPDAF

import assim_pdaf_mod as apm         # Variables for assimilation
import parallel_pdaf_mod as ppm      # Parallelization variables

# Call-back routines
# The functions are passed over to PDAF in the calls to pyPDAF.assimilate.
# This allows the user to specify the actual name of a routine.
# The PDAF-internal name of a subroutine can be different from the external name!

# Interface between model and PDAF, and prepoststep
from prepost_cb_pdaf import prepost_cb_pdaf            # User supplied pre/poststep routine
from coll_state_cb_pdaf import coll_state_cb_pdaf      # Collect a state vector from model fields
from dist_state_cb_pdaf import dist_state_cb_pdaf      # Distribute a state vector to model fields
from next_obs_cb_pdaf import next_obs_cb_pdaf          # Provide time step of next observation
# Localization of state vector: generic routines provided by PDAF
# +++ The generic routines use the information provided by
# +++ PDAFlocal.set_coords_p in init_pdaf: the number of local domains
# +++ (here one domain per element of the state vector) and the
# +++ coordinates of the domains. Without an offset map, the local state
# +++ vector is the single element domain_p of the global state vector
# +++ (dim_l=1). For larger local state vectors, e.g. holding both model
# +++ fields at a grid point, one would call PDAFlocal.set_offset_map
# +++ in init_pdaf (with the offsets in local_map).
from pyPDAF.PDAFlocal import pdaf_init_n_domains_cb         # Provide number of local analysis domains
from pyPDAF.PDAFlocal import pdaf_init_dim_l_cb             # Initialize state dimension for local analysis domain
# Interface to PDAF-OMI for local and global filters
from callback_obs_pdafomi import init_dim_obs_pdafomi  # Get dimension of full obs. vector for process-local domain
from callback_obs_pdafomi import obs_op_pdafomi        # Obs. operator for full obs. vector for process-local domain
from callback_obs_pdafomi import init_dim_obs_l_pdafomi  # Get dimension of obs. vector for local analysis domain
# Subroutine used for generating observations
from get_obs_cb_pdaf import get_obs_cb_pdaf            # Get vector of synthetic observations from PDAF


def assimilate_pdaf() -> None:
    """Call the PDAF assimilation routine"""

    # *********************************
    # *** Call assimilation routine ***
    # *********************************

    # +++ Note: The universal routine pyPDAF.assimilate can be used to
    # +++ execute all filter methods. The specified routines for localization
    # +++ are only executed if a local filter is used. If one uses
    # +++ exclusively global filters or the LEnKF, EnsRF or EAKF, one can use
    # +++ the specific routine pyPDAF.PDAF3.assimilate_global which does not
    # +++ include the arguments for localization. This would avoid to include
    # +++ routines that are never called for global filters.

    # Call universal PDAF3 ensemble assimilation routine
    if apm.filtertype != apm.PDAF_DA_GENOBS:
        status_pdaf = pyPDAF.assimilate(coll_state_cb_pdaf, dist_state_cb_pdaf,
                                        init_dim_obs_pdafomi, obs_op_pdafomi,
                                        pdaf_init_n_domains_cb, pdaf_init_dim_l_cb,
                                        init_dim_obs_l_pdafomi,
                                        prepost_cb_pdaf, next_obs_cb_pdaf)
    else:
        # Observation generation has its own OMI interface routine
        status_pdaf = pyPDAF.PDAF3.generate_obs(coll_state_cb_pdaf, dist_state_cb_pdaf,
                                                init_dim_obs_pdafomi, obs_op_pdafomi,
                                                get_obs_cb_pdaf,
                                                prepost_cb_pdaf, next_obs_cb_pdaf)


    # ************************
    # *** Check error flag ***
    # ************************

    if status_pdaf != 0:
        print(f'\n ERROR {status_pdaf:3d} in PDAF3_assimilate - stopping! '
              f'(Process {ppm.myproc_ens:4d})\n', flush=True)
        pyPDAF.PDAF.abort(1)
