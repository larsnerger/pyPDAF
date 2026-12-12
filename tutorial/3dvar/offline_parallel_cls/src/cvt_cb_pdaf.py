"""Control variable transformation for 3D-Var

User-supplied call-back routine for PDAF.

Used in 3D-Var and hybrid 3D-Var.

The routine is called during the analysis step of
parameterized 3D-Var (subtype 0) or hybrid 3D-Var (subtypes 3, 4).
It has to apply the control variable transformation, i.e. the
square-root of the background error covariance matrix B^1/2,
to a control vector v_p: Vv_p = B^1/2 v_p.

For domain decomposition, the action is on the control vector
for the process-local part of the state vector. In addition the
control vector can also be distributed (in case of type_opt=12
or 13). Then the global control vector is first gathered.

The call-back routine is the method cvt_cb_pdaf of the class Cvt.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (3dvar/offline_parallel)
* Later revisions - see repository log
"""
import numpy as np
from mpi4py import MPI

from assim_pdaf_mod import AssimPDAF    # Assimilation variables
from parallel_pdaf_mod import Parallel  # Parallelization variables
from covar_pdaf_mod import Covar        # Variables for covariance operations


class Cvt:
    """Apply the control variable transformation

    Attributes
    ----------
    apm : AssimPDAF
        Assimilation variables
    pe : Parallel
        Parallelization variables
    covar : Covar
        Matrices for the covariance operations
    """

    def __init__(self, apm: AssimPDAF, pe: Parallel, covar: Covar) -> None:
        self.apm = apm
        self.pe = pe
        self.covar = covar

    def cvt_cb_pdaf(self, iter: int, dim_p: int, dim_cvec_p: int,
                    v_p: np.ndarray, Vv_p: np.ndarray) -> np.ndarray:
        """Apply the control variable transformation

        Parameters
        ----------
        iter : int
            Iteration of optimization
        dim_p : int
            Process-local state dimension
        dim_cvec_p : int
            Process-local dimension of control vector
        v_p : ndarray
            Process-local control vector, shape (dim_cvec_p,)
        Vv_p : ndarray
            Process-local result vector, shape (dim_p,)

        Returns
        -------
        Vv_p : ndarray
            Process-local result vector
        """
        covar = self.covar

        # ****************************************************
        # *** Transform control variable to state increment ***
        # ****************************************************

        if self.apm.type_opt in (12, 13):

            # *** Parallel solvers: the control vector is distributed ***

            # Gather global control vector
            v_g = np.zeros(self.apm.dim_cvec)
            MPI.Comm.f2py(self.pe.COMM_assim).Allgatherv(
                v_p, [v_g, covar.dims_cv_p, covar.off_cv_p, MPI.DOUBLE])

            Vv_p[:] = covar.Vmat_p @ v_g

        else:

            # *** Full control vector on each process ***

            Vv_p[:] = covar.Vmat_p @ v_p

        return Vv_p
