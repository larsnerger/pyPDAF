"""Adjoint control variable transformation for 3D-Var

User-supplied call-back routine for PDAF.

Used in 3D-Var and hybrid 3D-Var.

The routine is called during the analysis step of
parameterized 3D-Var (subtype 0) or hybrid 3D-Var (subtypes 3, 4).
It has to apply the adjoint control variable transformation,
i.e. the transpose of B^1/2, to a state vector Vv_p:
v_p = (B^1/2)^T Vv_p.

The call-back routine is the method cvt_adj_cb_pdaf of the
class CvtAdj.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (3dvar/offline)
* Later revisions - see repository log
"""
import numpy as np

from covar_pdaf_mod import Covar     # Variables for covariance operations


class CvtAdj:
    """Apply the adjoint control variable transformation

    Attributes
    ----------
    covar : Covar
        Matrices for the covariance operations
    """

    def __init__(self, covar: Covar) -> None:
        self.covar = covar

    def cvt_adj_cb_pdaf(self, iter: int, dim_p: int, dim_cvec: int,
                        Vv_p: np.ndarray, v_p: np.ndarray) -> np.ndarray:
        """Apply the adjoint control variable transformation

        Parameters
        ----------
        iter : int
            Iteration of optimization
        dim_p : int
            Process-local state dimension
        dim_cvec : int
            Dimension of control vector
        Vv_p : ndarray
            Process-local input vector, shape (dim_p,)
        v_p : ndarray
            Process-local result vector, shape (dim_cvec,)

        Returns
        -------
        v_p : ndarray
            Process-local result vector
        """

        # ***********************************************
        # *** Apply adjoint control vector transform ***
        # ***********************************************

        v_p[:] = self.covar.Vmat_p.T @ Vv_p

        return v_p
