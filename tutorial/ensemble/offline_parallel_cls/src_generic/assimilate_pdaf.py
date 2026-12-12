"""Interface routine to call PDAF analysis step with offline coupling

For the offline coupled mode of PDAF this routine performs a
single analysis step. It calls the PDAF offline assimilation
routine pyPDAF.assim_offline (PDAF3_assim_offline).

In this routine, the call-back routines for PDAF are specified.
They are methods of the objects that are collected in the DASystem
object `das` created by init_pdaf. This allows the user to specify
the actual name of a routine. The PDAF-internal name of a subroutine
can be different from the external name!

The routine is generic, but has to be part of the user code
because one might want to adapt the names of call-back routines.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (ensemble/offline)
* Later revisions - see repository log
"""
import pyPDAF

import assim_pdaf_mod                # Identifiers of DA methods
from init_pdaf import DASystem       # Objects of the DA system


def assimilate_pdaf(das: DASystem) -> None:
    """Call the PDAF offline assimilation routine

    Parameters
    ----------
    das : DASystem
        Objects of the DA system (created by init_pdaf)
    """

    # Call-back routines:
    # Interface between model and PDAF, and prepoststep
    #   das.prepost.prepost_cb_pdaf               - User supplied pre/poststep routine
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

    # +++ Note: The universal routine pyPDAF.assim_offline can be used to
    # +++ execute all filter methods. The specified routines for localization
    # +++ are only executed if a local filter is used. If one uses
    # +++ exclusively global filters or the LEnKF, EnsRF or EAKF, one can use
    # +++ the specific routine pyPDAF.PDAF3.assim_offline_global which does not
    # +++ include the arguments for localization. This would avoid to include
    # +++ routines that are never called for global filters.

    # Call universal PDAF3 ensemble assimilation routine
    if das.apm.filtertype != assim_pdaf_mod.PDAF_DA_GENOBS:
        status_pdaf = pyPDAF.assim_offline(das.obs.init_dim_obs_pdafomi,
                                           das.obs.obs_op_pdafomi,
                                           das.init_n_domains.init_n_domains_cb_pdaf,
                                           das.init_dim_l.init_dim_l_cb_pdaf,
                                           das.obs.init_dim_obs_l_pdafomi,
                                           das.prepost.prepost_cb_pdaf)
    else:
        # Observation generation has its own OMI interface routine
        status_pdaf = pyPDAF.PDAF3.generate_obs_offline(das.obs.init_dim_obs_pdafomi,
                                                        das.obs.obs_op_pdafomi,
                                                        das.get_obs.get_obs_cb_pdaf,
                                                        das.prepost.prepost_cb_pdaf)


    # ************************
    # *** Check error flag ***
    # ************************

    if status_pdaf != 0:
        print(f'\n ERROR {status_pdaf:3d} in PDAF3_assim_offline - stopping! '
              f'(Process {das.pe.myproc_ens:4d})\n', flush=True)
        pyPDAF.PDAF.abort(1)
