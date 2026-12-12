"""Covariance operations for 3D-Var

This module provides the class Covar holding the matrices
for the covariance operations in 3D-Var and the method
init_covar_pdaf to initialize the square-root of the
background error covariance matrix B^1/2.

In this tutorial, B^1/2 is computed from an ensemble of model
states, which is read from files: The columns of B^1/2 are the
ensemble perturbations scaled by 1/sqrt(dim_cvec-1).

With parallelization, the matrices Vmat_p and Vmat_ens_p
hold the rows for the process-local sub-domain of the state.
For the parallel solvers (type_opt=12 or 13) also the control
vector is distributed over the processes. The method
init_cvec_decomp_pdaf initializes the dimensions and offsets
of the process-local parts of the control vectors.

This variant is for the online coupling with a parallelized
model. The analysis is computed by the processes of the first
model task (COMM_assim). As init_pdaf is executed by all processes,
the decomposition of the control vector is initialized using the
communicator of each model task (COMM_model), which has the same
size as COMM_assim.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (3dvar/online_parallel)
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
    dims_cv_p, off_cv_p : ndarray
        Process-local dimensions and offsets of the control vector
        (for type_opt=12 and 13)
    dims_cv_ens_p, off_cv_ens_p : ndarray
        Process-local dimensions and offsets of the ensemble control
        vector (for type_opt=12 and 13)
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

        # Decomposition of the control vectors (for type_opt=12 and 13)
        self.dims_cv_p: np.ndarray = np.zeros(0, dtype=np.intc)      # Process-local dimensions of control vector
        self.off_cv_p: np.ndarray = np.zeros(0, dtype=np.intc)       # Offsets of process-local control vector
        self.dims_cv_ens_p: np.ndarray = np.zeros(0, dtype=np.intc)  # Process-local dimensions of ensemble control vector
        self.off_cv_ens_p: np.ndarray = np.zeros(0, dtype=np.intc)   # Offsets of process-local ensemble control vector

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

        if self.pe.myproc_ens == 0:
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

    def init_cvec_decomp_pdaf(self, dim_cvec: int, dim_cvec_ens: int) -> tuple[int, int]:
        """Initialize decomposition of control vectors

        For the parallel solvers (type_opt=12 or 13) the control
        vectors are distributed over the processes.
        This routine initializes the process-local dimensions and
        offsets in the arrays dims_cv_p/off_cv_p (parameterized
        part) and dims_cv_ens_p/off_cv_ens_p (ensemble part) and
        returns the process-local dimensions that are later
        provided to PDAF.

        For the other solvers, the full control vectors are used
        on each process.

        Parameters
        ----------
        dim_cvec : int
            Dimension of control vector
        dim_cvec_ens : int
            Dimension of ensemble control vector

        Returns
        -------
        dim_cvec_p : int
            Process-local dimension of control vector
        dim_cvec_ens_p : int
            Process-local dimension of ensemble control vector
        """
        apm = self.apm
        pe = self.pe
        parallel_solver = apm.type_opt in (12, 13)

        # *** Parameterized part of the control vector ***
        # (used in parameterized and hybrid 3D-Var)

        if apm.filtertype == 200 and apm.subtype in (0, 3, 4) and parallel_solver:

            # Distribute control vector over processes
            self.dims_cv_p, self.off_cv_p = self._decompose_dimcv(dim_cvec, pe.nproc_model)

            dim_cvec_p = int(self.dims_cv_p[pe.myproc_model])

        else:
            # Full control vector on each process
            dim_cvec_p = dim_cvec

        # *** Ensemble part of the control vector ***
        # (used in ensemble and hybrid 3D-Var)

        if apm.filtertype == 200 and apm.subtype > 0 and parallel_solver:

            # Distribute ensemble control vector over processes
            self.dims_cv_ens_p, self.off_cv_ens_p = self._decompose_dimcv(dim_cvec_ens, pe.nproc_model)

            dim_cvec_ens_p = int(self.dims_cv_ens_p[pe.myproc_model])

        else:
            # Full ensemble control vector on each process
            dim_cvec_ens_p = dim_cvec_ens

        # *** Screen output ***

        if apm.filtertype == 200 and parallel_solver and pe.myproc_ens == 0 and apm.screen > 0:

            if apm.subtype == 0:
                # Parameterized 3D-Var
                print(f'\nmodel-PDAF     -- Decomposition of control vector over{pe.nproc_model:3d} processes')
                print('model-PDAF      proc.   dims_cv_p  off_cv_p')
                for i in range(pe.nproc_model):
                    print(f'model-PDAF     {i:5d}{self.dims_cv_p[i]:10d}{self.off_cv_p[i]:10d}')

            elif apm.subtype in (1, 2):
                # Ensemble 3D-Var
                print(f'\nmodel-PDAF     -- Decomposition of ensemble control vector over{pe.nproc_model:3d} processes')
                print('model-PDAF      proc.   dims_cv_ens_p  off_cv_ens_p')
                for i in range(pe.nproc_model):
                    print(f'model-PDAF     {i:5d}{self.dims_cv_ens_p[i]:12d}{self.off_cv_ens_p[i]:14d}')

            elif apm.subtype in (3, 4):
                # Hybrid 3D-Var
                print(f'\nmodel-PDAF     -- Decomposition of control vectors over{pe.nproc_model:3d} processes')
                print('model-PDAF      proc.   dims_cv_p  off_cv_p   dims_cv_ens_p  off_cv_ens_p')
                for i in range(pe.nproc_model):
                    print(f'model-PDAF     {i:5d}{self.dims_cv_p[i]:10d}{self.off_cv_p[i]:10d}'
                          f'{self.dims_cv_ens_p[i]:14d}{self.off_cv_ens_p[i]:14d}')

        return dim_cvec_p, dim_cvec_ens_p

    @staticmethod
    def _decompose_dimcv(dim: int, nproc: int) -> tuple[np.ndarray, np.ndarray]:
        """Distribute a vector of size dim over nproc processes

        The first (dim mod nproc) processes get one element more.

        Returns
        -------
        dims_p : ndarray
            Process-local dimensions
        off_p : ndarray
            Process offsets
        """
        dims_p = np.full(nproc, dim // nproc, dtype=np.intc)
        dims_p[:dim - nproc * (dim // nproc)] += 1

        off_p = np.zeros(nproc, dtype=np.intc)
        off_p[1:] = np.cumsum(dims_p)[:-1]

        return dims_p, off_p
