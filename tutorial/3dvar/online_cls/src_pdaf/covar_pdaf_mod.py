"""Covariance operations for 3D-Var

This module provides the class Covar holding the matrices
for the covariance operations in 3D-Var and the method
init_covar_pdaf to initialize the square-root of the
background error covariance matrix B^1/2.

In this tutorial, B^1/2 is computed from an ensemble of model
states, which is read from files: The columns of B^1/2 are the
ensemble perturbations scaled by 1/sqrt(dim_cvec-1).

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (3dvar/offline)
* Later revisions - see repository log
"""
import numpy as np
import pyPDAF

from assim_pdaf_mod import AssimPDAF        # Assimilation variables
from parallel_pdaf_mod import Parallel      # Parallelization variables
from io_pdaf_mod import IOPDAF              # File operations


class Covar:
    """Matrices for the covariance operations in 3D-Var

    Attributes
    ----------
    mcols_cvec_ens : int
        Multiplication factor for the number of columns of the
        ensemble control vector (to simulate localization)
    Vmat_p : ndarray
        Square-root of B for 3D-Var and hybrid 3D-Var,
        shape (dim_state_p, dim_cvec)
    Vmat_ens_p : ndarray
        Square-root of B for ensemble 3D-Var,
        shape (dim_state_p, dim_cvec_ens)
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

        self.mcols_cvec_ens: int = 1                       # Multiplication factor for number of columns
        self.Vmat_p: np.ndarray = np.zeros((0, 0), order='F')      # square-root of B for 3D-Var and hybrid 3D-Var
        self.Vmat_ens_p: np.ndarray = np.zeros((0, 0), order='F')  # square-root of B for ensemble 3D-Var

    def init_covar_pdaf(self) -> None:
        """Initialize the square-root of the covariance matrix B

        The columns of B^1/2 are computed from an ensemble of
        dim_cvec model states read from files.
        """
        dim_state_p = self.apm.dim_state_p
        dim_cvec = self.apm.dim_cvec

        # *****************************
        # *** Initialize B^1/2      ***
        # *****************************

        if self.pe.myproc_assim == 0:
            print('\nmodel-PDAF     Initialize B^1/2 for 3D-Var')
            print('model-PDAF     --- read ensemble from files')
            print(f'model-PDAF     --- members in B^1/2:  {dim_cvec:5d}')

        # Allocate matrix holding B^1/2 (from ensemble)
        self.Vmat_p = np.zeros((dim_state_p, dim_cvec), order='F')

        # *** Read ensemble states from files
        for member in range(1, dim_cvec + 1):
            self.io.read_ensstate_pdaf(member, self.Vmat_p[:, member - 1])

        # *** Compute ensemble perturbations
        state_p, flag = pyPDAF.PDAF.diag_ensmean(dim_state_p, dim_cvec,
                                                 np.zeros(dim_state_p), self.Vmat_p)

        for member in range(dim_cvec):
            self.Vmat_p[:, member] = self.Vmat_p[:, member] - state_p

        # *** Scale perturbations to obtain B^1/2
        fact = 1.0 / np.sqrt(float(dim_cvec - 1))
        self.Vmat_p[:, :] = self.Vmat_p * fact
