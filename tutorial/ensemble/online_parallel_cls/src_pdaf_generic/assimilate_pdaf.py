"""Interface routine to call PDAF analysis step in fully-parallel online mode

For the online coupled mode of PDAF this routine is called during
the model integrations at each time step. It calls the PDAF assimilation
routine pyPDAF.assimilate (PDAF3_assimilate), which checks whether operations
are to be done during the forecast phase (e.g. IAU) and whether the
forecast phase is completed. If so, the analysis step is computed inside PDAF.

In this routine, the call-back routines for PDAF are specified.
They are methods of the objects that are collected in the DASystem
object created by init_pdaf. This allows the user to specify
the actual name of a routine. The PDAF-internal name of a subroutine
can be different from the external name!

Since the model calls this routine without arguments, the DASystem
object is taken from the module variable `das` of init_pdaf.

The routine is generic, but has to be part of the user code
because one might want to adapt the names of call-back routines.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (ensemble/online)
* Later revisions - see repository log
"""
import pyPDAF

import assim_pdaf_mod                # Identifiers of DA methods
import init_pdaf as init_pdaf_mod    # Holds the objects of the DA system (das)


def assimilate_pdaf() -> None:
    """Call the PDAF assimilation routine"""

    # Objects of the DA system (created by init_pdaf)
    das = init_pdaf_mod.das

    # Call-back routines:
    # Interface between model and PDAF, and prepoststep
    #   das.prepost.prepost_cb_pdaf               - User supplied pre/poststep routine
    #   das.coll_state.coll_state_cb_pdaf         - Collect a state vector from model fields
    #   das.dist_state.dist_state_cb_pdaf         - Distribute a state vector to model fields
    #   das.next_obs.next_obs_cb_pdaf             - Provide time step of next observation
    # Localization of state vector
    #   das.init_dim_l.init_dim_l_cb_pdaf         - Initialize state dimension for local analysis domain
    #   das.init_n_domains.init_n_domains_cb_pdaf - Provide number of local analysis domains
    # Interface to PDAF-OMI for local and global filters
    #   das.obs.init_dim_obs_pdafomi              - Get dimension of full obs. vector for process-local domain
    #   das.obs.obs_op_pdafomi                    - Obs. operator for full obs. vector for process-local domain
    #   das.obs.init_dim_obs_l_pdafomi            - Get dimension of obs. vector for local analysis domain
    # Subroutine used for generating observations
    #   das.get_obs.get_obs_cb_pdaf               - Get vector of synthetic observations from PDAF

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
    if das.apm.filtertype != assim_pdaf_mod.PDAF_DA_GENOBS:
        status_pdaf = pyPDAF.assimilate(das.coll_state.coll_state_cb_pdaf,
                                        das.dist_state.dist_state_cb_pdaf,
                                        das.obs.init_dim_obs_pdafomi,
                                        das.obs.obs_op_pdafomi,
                                        das.init_n_domains.init_n_domains_cb_pdaf,
                                        das.init_dim_l.init_dim_l_cb_pdaf,
                                        das.obs.init_dim_obs_l_pdafomi,
                                        das.prepost.prepost_cb_pdaf,
                                        das.next_obs.next_obs_cb_pdaf)
    else:
        # Observation generation has its own OMI interface routine
        status_pdaf = pyPDAF.PDAF3.generate_obs(das.coll_state.coll_state_cb_pdaf,
                                                das.dist_state.dist_state_cb_pdaf,
                                                das.obs.init_dim_obs_pdafomi,
                                                das.obs.obs_op_pdafomi,
                                                das.get_obs.get_obs_cb_pdaf,
                                                das.prepost.prepost_cb_pdaf,
                                                das.next_obs.next_obs_cb_pdaf)


    # ************************
    # *** Check error flag ***
    # ************************

    if status_pdaf != 0:
        print(f'\n ERROR {status_pdaf:3d} in PDAF3_assimilate - stopping! '
              f'(Process {das.pe.myproc_ens:4d})\n', flush=True)
        pyPDAF.PDAF.abort(1)
