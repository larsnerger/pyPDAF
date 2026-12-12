"""Initialize state for 3D-Var

User-supplied call-back routine for PDAF.

Used in 3D-Var with parameterized covariances (subtype 0).

The routine is called by PDAF when the DA is initialized
(with pyPDAF.init). It has to initialize the state estimate
for 3D-Var. The state is stored in ens_p[:, 0] (dim_ens=1).
The covariance matrix B is initialized separately in
covar_pdaf_mod (method init_covar_pdaf).

The routine is called by all filter processes and
initializes the state for the process-local domain.

The call-back routine is the method init_3dvar_cb_pdaf of the
class Init3DVar.

This routine is generic; the specific initialization are the
file reading operations in the io-module.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (3dvar/offline)
* Later revisions - see repository log
"""
import numpy as np
import pyPDAF

from assim_pdaf_mod import AssimPDAF    # Assimilation variables
from parallel_pdaf_mod import Parallel  # Assimilation parallelization variables
from io_pdaf_mod import IOPDAF          # File operations


class Init3DVar:
    """Initialize the state for 3D-Var

    Attributes
    ----------
    apm : AssimPDAF
        Assimilation variables
    pe : Parallel
        Parallelization variables
    io : IOPDAF
        File operations
    """

    def __init__(self, apm: AssimPDAF, pe: Parallel, io: IOPDAF) -> None:
        self.apm = apm
        self.pe = pe
        self.io = io

    def init_3dvar_cb_pdaf(self, filtertype: int, dim_p: int, dim_ens: int,
                           state_p: np.ndarray, uinv: np.ndarray, ens_p: np.ndarray,
                           flag: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, int]:
        """Initialize the state for 3D-Var

        Parameters
        ----------
        filtertype : int
            Type of filter to initialize
        dim_p : int
            Process-local state dimension
        dim_ens : int
            Size of ensemble (=1 for 3D-Var)
        state_p : ndarray
            Process-local model state
        uinv : ndarray
            Array not referenced for 3D-Var
        ens_p : ndarray
            Process-local state ensemble, shape (dim_p, dim_ens)
        flag : int
            PDAF status flag

        Returns
        -------
        state_p, uinv, ens_p, flag
        """
        apm = self.apm
        dim_cvec = apm.dim_cvec

        # **********************
        # *** INITIALIZATION ***
        # **********************

        if self.pe.myproc_assim == 0:
            print('\nmodel-PDAF     Initialize state')
            if apm.type_ens_init == 1:
                print('model-PDAF     --- initialize as ensemble mean')
                print(f'model-PDAF     --- Ensemble size:  {dim_cvec:5d}')
            elif apm.type_ens_init == 2:
                print('model-PDAF     --- read state from model files')
            elif apm.type_ens_init == 3:
                print('model-PDAF     --- read state from covariance matrix file')


        # ****************************
        # *** Initialize the state ***
        # ****************************

        if apm.type_ens_init == 1:

            # *** Initialize state as mean of an ensemble read from files

            states_p = np.zeros((dim_p, dim_cvec), order='F')
            for member in range(1, dim_cvec + 1):
                self.io.read_ensstate_pdaf(member, states_p[:, member - 1])

            state_p[:], flag = pyPDAF.PDAF.diag_ensmean(dim_p, dim_cvec, state_p, states_p)

        elif apm.type_ens_init == 2:

            # *** Read state from model file
            self.io.read_state_pdaf(state_p)

        elif apm.type_ens_init == 3:

            # *** Read mean state from covariance matrix file
            self.io.read_mean_covar_pdaf(state_p)

        # The state for 3D-Var is the first ensemble member
        ens_p[:, 0] = state_p

        return state_p, uinv, ens_p, flag
