"""Initialize ensemble

User-supplied call-back routine for PDAF.

Used in all DA methods.

The routine is called by PDAF when the DA is initialized.
It has to initialize an ensemble of dim_ens states.

The routine is called by all filter processes and
initializes the ensemble for the process-local domain.

This routine is generic; the specific initialization are the
file reading operations in the io-module. The ensemble is
either directly read from model files or it can be generated
by 2nd order exact sampling from a covariance matrix.

__Revision history:__
* 2026-11 - Python version of the PDAF tutorial code (ensemble/online)
* Later revisions - see repository log
"""
import numpy as np
import pyPDAF

import assim_pdaf_mod as apm         # Assimilation variables
import parallel_pdaf_mod as ppm      # Assimilation parallelization variables
import io_pdaf_mod                   # File operations


def init_ens_cb_pdaf(filtertype: int, dim_p: int, dim_ens: int,
                     state_p: np.ndarray, uinv: np.ndarray, ens_p: np.ndarray,
                     flag: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, int]:
    """Initialize the ensemble

    Parameters
    ----------
    filtertype : int
        Type of filter to initialize
    dim_p : int
        Process-local state dimension
    dim_ens : int
        Size of ensemble
    state_p : ndarray
        Process-local model state
        (It is not necessary to initialize the array 'state_p' for ensemble filters.
        It is available here only for convenience and can be used freely.)
    uinv : ndarray
        Array not referenced for ensemble filters
    ens_p : ndarray
        Process-local state ensemble, shape (dim_p, dim_ens)
    flag : int
        PDAF status flag

    Returns
    -------
    state_p, uinv, ens_p, flag
    """

    # **********************
    # *** INITIALIZATION ***
    # **********************

    # *** Generate full ensemble on filter-process 0 ***
    if ppm.myproc_assim == 0:
        print('\nmodel-PDAF     Initialize state ensemble')
        if apm.type_ens_init in (1, 2, 3):
            print('model-PDAF     --- read ensemble from files')
            if apm.type_ens_init == 2:
                print('model-PDAF     --- read central state from model files')
            elif apm.type_ens_init == 3:
                print('model-PDAF     --- read ensemble mean from covariance matrix file')
        elif apm.type_ens_init == 4:
            print('model-PDAF     --- generate ensemble from covariance matrix with 2nd-order exact sampling')
        else:
            print('model-PDAF     ERROR in init_ens_cb_pdaf: no valid type for ensemble initialization')
        print(f'model-PDAF     --- Ensemble size:  {dim_ens:5d}')


    # ********************************
    # *** Initialize ensemble      ***
    # ********************************

    if apm.type_ens_init in (1, 2, 3):

        # *************************************************
        # *** Initialize ensemble reading model outputs ***
        # *************************************************

        # *** Read fields from ensemble files
        for member in range(1, dim_ens + 1):
            io_pdaf_mod.read_ensstate_pdaf(member, ens_p[:, member - 1])

        # *** Replace ensemble mean state by mean from covariance matrix file
        if apm.type_ens_init in (2, 3):

            if ppm.myproc_assim == 0:
                print('model-PDAF     --- set ensemble mean state')

            # Compute and substract ensemble mean
            state_p[:], flag = pyPDAF.PDAF.diag_ensmean(dim_p, dim_ens, state_p, ens_p)
            ens_p[:, :] = ens_p - state_p[:, None]

            # Read new ensemble mean state
            if apm.type_ens_init == 2:
                # Read state from model file and add this as new mean
                io_pdaf_mod.read_state_pdaf(state_p)
            elif apm.type_ens_init == 3:
                # Read mean from covariance matrix file and add new mean
                io_pdaf_mod.read_mean_covar_pdaf(state_p)

            # Add new ensemble mean state
            ens_p[:, :] = ens_p + state_p[:, None]

    elif apm.type_ens_init == 4:

        # **************************************************
        # *** Initialize ensemble from covariance matrix ***
        # **************************************************

        # *** Read initial state and covar matrix ***

        eofs, svals = io_pdaf_mod.read_covar_pdaf(dim_ens, state_p)


        # *** Generate ensemble of model states ***

        if ppm.myproc_assim == 0:
            print('model-PDAF     --- generate state ensemble')

        # Use PDAF routine for second-order exact sampling
        _, state_p[:], ens_p[:, :], flag = \
            pyPDAF.PDAF.sample_ens(dim_p, dim_ens, eofs, svals, state_p, 1, flag)

    return state_p, uinv, ens_p, flag
