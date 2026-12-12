"""Ensemble control variable transformation for 3D-Var

User-supplied call-back routine for PDAF.

Used in ensemble 3D-Var and hybrid 3D-Var.

The routine is called during the analysis step of
ensemble 3D-Var (subtypes 1, 2) or hybrid 3D-Var (subtypes 3, 4).
It has to apply the ensemble control variable transformation,
i.e. the square-root of the ensemble covariance matrix, to a
control vector v_p: Vv_p = V_ens v_p.

In the first iteration, the matrix V_ens is computed from the
ensemble perturbations, scaled by 1/sqrt(dim_cvec_ens-1). With
mcols_cvec_ens > 1, the perturbations are repeated mcols_cvec_ens
times. This simulates the size of the control vector that would
result from a localization of the ensemble covariances.

The call-back routine is the method cvt_ens_cb_pdaf of the
class CvtEns.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (3dvar/offline)
* Later revisions - see repository log
"""
import numpy as np

from covar_pdaf_mod import Covar     # Variables for covariance operations


class CvtEns:
    """Apply the ensemble control variable transformation

    Attributes
    ----------
    covar : Covar
        Matrices for the covariance operations
    """

    def __init__(self, covar: Covar) -> None:
        self.covar = covar

    def cvt_ens_cb_pdaf(self, iter: int, dim_p: int, dim_ens: int, dim_cvec_ens: int,
                        ens_p: np.ndarray, v_p: np.ndarray, Vv_p: np.ndarray) -> np.ndarray:
        """Apply the ensemble control variable transformation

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
        v_p : ndarray
            Process-local control vector, shape (dim_cvec_ens,)
        Vv_p : ndarray
            Process-local state increment, shape (dim_p,)

        Returns
        -------
        Vv_p : ndarray
            Process-local state increment
        """
        covar = self.covar

        # ****************************************************
        # *** Initialize perturbation matrix in first call ***
        # ****************************************************

        if iter == 1:

            fact = 1.0 / np.sqrt(float(dim_cvec_ens - 1))

            covar.Vmat_ens_p = np.zeros((dim_p, dim_cvec_ens), order='F')

            # Compute ensemble mean (stored in Vv_p)
            Vv_p[:] = 0.0
            invdimens = 1.0 / float(dim_ens)
            for member in range(dim_ens):
                Vv_p[:] = Vv_p + invdimens * ens_p[:, member]

            # Scaled ensemble perturbations
            for member in range(dim_ens):
                covar.Vmat_ens_p[:, member] = fact * (ens_p[:, member] - Vv_p)

            # Repeat perturbations for mcols_cvec_ens > 1
            for i in range(2, covar.mcols_cvec_ens + 1):
                for member in range((i-1)*dim_ens, i*dim_ens):
                    covar.Vmat_ens_p[:, member] = covar.Vmat_ens_p[:, member - (i-1)*dim_ens]


        # ****************************************************
        # *** Transform control variable to state increment ***
        # ****************************************************

        Vv_p[:] = covar.Vmat_ens_p @ v_p

        return Vv_p
