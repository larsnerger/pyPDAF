"""Adjoint control variable transformation for 3D-Var

User-supplied call-back routine for PDAF.

Used in 3D-Var and hybrid 3D-Var.

The routine is called during the analysis step of
parameterized 3D-Var (subtype 0) or hybrid 3D-Var (subtypes 3, 4).
It has to apply the adjoint control variable transformation,
i.e. the transpose of B^1/2, to a state vector Vv_p:
v_p = (B^1/2)^T Vv_p.

For domain decomposition, each process holds the rows of B^1/2
for its sub-domain. Thus the product gives partial sums, which
are added over all processes. If the control vector is
distributed (type_opt=12 or 13), each process keeps its part.

The call-back routine is the method cvt_adj_cb_pdaf of the
class CvtAdj.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (3dvar/offline_parallel)
* Later revisions - see repository log
"""
import numpy as np
from mpi4py import MPI

from assim_pdaf_mod import AssimPDAF    # Assimilation variables
from parallel_pdaf_mod import Parallel  # Parallelization variables
from covar_pdaf_mod import Covar        # Variables for covariance operations


class CvtAdj:
    """Apply the adjoint control variable transformation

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

    def cvt_adj_cb_pdaf(self, iter: int, dim_p: int, dim_cvec_p: int,
                        Vv_p: np.ndarray, v_p: np.ndarray) -> np.ndarray:
        """Apply the adjoint control variable transformation

        Parameters
        ----------
        iter : int
            Iteration of optimization
        dim_p : int
            Process-local state dimension
        dim_cvec_p : int
            Process-local dimension of control vector
        Vv_p : ndarray
            Process-local input vector, shape (dim_p,)
        v_p : ndarray
            Process-local result vector, shape (dim_cvec_p,)

        Returns
        -------
        v_p : ndarray
            Process-local result vector
        """
        covar = self.covar
        comm_assim = MPI.Comm.f2py(self.pe.COMM_assim)

        # ***********************************************
        # *** Apply adjoint control vector transform ***
        # ***********************************************

        # Partial sums for the process-local rows of B^1/2
        v_g_part = covar.Vmat_p.T @ Vv_p

        if self.apm.type_opt in (12, 13):

            # *** Parallel solvers: the control vector is distributed ***

            v_g = np.zeros(self.apm.dim_cvec)
            comm_assim.Allreduce(v_g_part, v_g, op=MPI.SUM)

            off = covar.off_cv_p[self.pe.myproc_assim]
            v_p[:] = v_g[off : off + dim_cvec_p]

        else:

            # *** Full control vector on each process ***

            comm_assim.Allreduce(v_g_part, v_p, op=MPI.SUM)

        return v_p
