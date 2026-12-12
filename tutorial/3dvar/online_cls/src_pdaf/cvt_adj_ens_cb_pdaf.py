"""Adjoint ensemble control variable transformation for 3D-Var

User-supplied call-back routine for PDAF.

Used in ensemble 3D-Var and hybrid 3D-Var.

The routine is called during the analysis step of
ensemble 3D-Var (subtypes 1, 2) or hybrid 3D-Var (subtypes 3, 4).
It has to apply the adjoint ensemble control variable
transformation, i.e. the transpose of V_ens, to a state vector
Vv_p: v_p = V_ens^T Vv_p. The matrix V_ens is initialized in
cvt_ens_cb_pdaf, which is called before this routine.

The call-back routine is the method cvt_adj_ens_cb_pdaf of the
class CvtAdjEns.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (3dvar/offline)
* Later revisions - see repository log
"""
import numpy as np

from covar_pdaf_mod import Covar     # Variables for covariance operations


class CvtAdjEns:
    """Apply the adjoint ensemble control variable transformation

    Attributes
    ----------
    covar : Covar
        Matrices for the covariance operations
    """

    def __init__(self, covar: Covar) -> None:
        self.covar = covar

    def cvt_adj_ens_cb_pdaf(self, iter: int, dim_p: int, dim_ens: int, dim_cvec_ens: int,
                            ens_p: np.ndarray, Vv_p: np.ndarray, v_p: np.ndarray) -> np.ndarray:
        """Apply the adjoint ensemble control variable transformation

        Parameters
        ----------
        iter : int
            Iteration of optimization
        dim_p : int
            Process-local dimension of state
        dim_ens : int
            Ensemble size
        dim_cvec_ens : int
            Dimension of control vector
        ens_p : ndarray
            Process-local ensemble, shape (dim_p, dim_ens)
        Vv_p : ndarray
            Process-local input vector, shape (dim_p,)
        v_p : ndarray
            Process-local result vector, shape (dim_cvec_ens,)

        Returns
        -------
        v_p : ndarray
            Process-local result vector
        """

        # ***********************************************
        # *** Apply adjoint control vector transform ***
        # ***********************************************

        v_p[:] = self.covar.Vmat_ens_p.T @ Vv_p

        return v_p
