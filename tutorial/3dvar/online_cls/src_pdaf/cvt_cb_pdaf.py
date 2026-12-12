"""Control variable transformation for 3D-Var

User-supplied call-back routine for PDAF.

Used in 3D-Var and hybrid 3D-Var.

The routine is called during the analysis step of
parameterized 3D-Var (subtype 0) or hybrid 3D-Var (subtypes 3, 4).
It has to apply the control variable transformation, i.e. the
square-root of the background error covariance matrix B^1/2,
to a control vector v_p: Vv_p = B^1/2 v_p.

The call-back routine is the method cvt_cb_pdaf of the class Cvt.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (3dvar/offline)
* Later revisions - see repository log
"""
import numpy as np

from covar_pdaf_mod import Covar     # Variables for covariance operations


class Cvt:
    """Apply the control variable transformation

    Attributes
    ----------
    covar : Covar
        Matrices for the covariance operations
    """

    def __init__(self, covar: Covar) -> None:
        self.covar = covar

    def cvt_cb_pdaf(self, iter: int, dim_p: int, dim_cvec: int,
                    v_p: np.ndarray, Vv_p: np.ndarray) -> np.ndarray:
        """Apply the control variable transformation

        Parameters
        ----------
        iter : int
            Iteration of optimization
        dim_p : int
            Process-local state dimension
        dim_cvec : int
            Dimension of control vector
        v_p : ndarray
            Process-local control vector, shape (dim_cvec,)
        Vv_p : ndarray
            Process-local result vector, shape (dim_p,)

        Returns
        -------
        Vv_p : ndarray
            Process-local result vector
        """

        # ****************************************************
        # *** Transform control variable to state increment ***
        # ****************************************************

        Vv_p[:] = self.covar.Vmat_p @ v_p

        return Vv_p
