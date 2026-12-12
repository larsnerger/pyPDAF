"""Interface routine to call PDAF analysis step in fully-parallel online mode

For the online coupled mode of PDAF this routine is called during
the model integrations at each time step. It calls the PDAF assimilation
routine for 3D-Var methods pyPDAF.PDAF3.assimilate_3dvar_all
(PDAF3_assimilate_3dvar_all), which checks whether operations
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
* 2026-12 - Class-based Python version of the PDAF tutorial code (3dvar/online_parallel)
* Later revisions - see repository log
"""
import pyPDAF

import init_pdaf as init_pdaf_mod    # Holds the objects of the DA system (das)


def assimilate_pdaf() -> None:
    """Call the PDAF assimilation routine"""

    # Objects of the DA system (created by init_pdaf)
    das = init_pdaf_mod.das

    # Call-back routines:
    # Interface between model and PDAF, and prepoststep
    #   das.prepost.prepost_cb_pdaf               - User supplied pre/poststep routine (ensemble/hybrid 3D-Var)
    #   das.prepost_3dvar.prepost_3dvar_cb_pdaf   - User supplied pre/poststep routine for parameterized 3D-Var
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
    # Variational methods: 3D-Var/En3D-Var/Hybrid 3D-Var
    #   das.cvt_ens.cvt_ens_cb_pdaf               - Transform control vector into state vector (ensemble var)
    #   das.cvt_adj_ens.cvt_adj_ens_cb_pdaf       - Apply adjoint control vector transform matrix (ensemble var)
    #   das.cvt.cvt_cb_pdaf                       - Apply control vector transform matrix to control vector
    #   das.cvt_adj.cvt_adj_cb_pdaf               - Apply adjoint control vector transform matrix
    #   das.obs.obs_op_lin_pdafomi                - PDAF-OMI: Linearized observation operator
    #   das.obs.obs_op_adj_pdafomi                - PDAF-OMI: Adjoint observation operator

    # *********************************
    # *** Call assimilation routine ***
    # *********************************

    # +++ Note: The routine pyPDAF.PDAF3.assimilate_3dvar_all can be
    # +++ used to execute all 3D-Var methods. The specified routines for
    # +++ localization are only executed if a local ensemble filter is
    # +++ used (in En3D-Var and hybrid 3D-Var with LESTKF, subtypes 1 and 3).
    # +++ The routines for the ensemble control vector transform are only
    # +++ used in ensemble and hybrid 3D-Var, the routines for the
    # +++ parameterized transform only in 3D-Var and hybrid 3D-Var.

    if das.apm.subtype == 0:
        # Parameterized 3D-Var: use pre/poststep routine for 3D-Var
        prepost_cb = das.prepost_3dvar.prepost_3dvar_cb_pdaf
    else:
        # Ensemble and hybrid 3D-Var: use pre/poststep routine for ensembles
        prepost_cb = das.prepost.prepost_cb_pdaf

    status_pdaf = pyPDAF.PDAF3.assimilate_3dvar_all(das.coll_state.coll_state_cb_pdaf,
                                                    das.dist_state.dist_state_cb_pdaf,
                                                    das.obs.init_dim_obs_pdafomi,
                                                    das.obs.obs_op_pdafomi,
                                                    das.cvt_ens.cvt_ens_cb_pdaf,
                                                    das.cvt_adj_ens.cvt_adj_ens_cb_pdaf,
                                                    das.cvt.cvt_cb_pdaf,
                                                    das.cvt_adj.cvt_adj_cb_pdaf,
                                                    das.obs.obs_op_lin_pdafomi,
                                                    das.obs.obs_op_adj_pdafomi,
                                                    das.init_n_domains.init_n_domains_cb_pdaf,
                                                    das.init_dim_l.init_dim_l_cb_pdaf,
                                                    das.obs.init_dim_obs_l_pdafomi,
                                                    prepost_cb,
                                                    das.next_obs.next_obs_cb_pdaf)


    # ************************
    # *** Check error flag ***
    # ************************

    if status_pdaf != 0:
        print(f'\n ERROR {status_pdaf:3d} in PDAF3_assimilate - stopping! '
              f'(Process {das.pe.myproc_ens:4d})\n', flush=True)
        pyPDAF.PDAF.abort(1)
