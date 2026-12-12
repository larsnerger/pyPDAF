"""User-defined Pre/Poststep routine for 3D-Var

User-supplied call-back routine for PDAF.

Used in: 3D-Var

The routine is called for the 3D-Var with parameterized
covariances. It is called before and after the analysis.

The routine provides full access to the state estimate
to the user. Thus, user-controlled pre- and poststep
operations can be performed here. For example the
forecast and analysis states can be analyzed.
Further, statistics comparing the state estimate with the
assimilated observations can be computed here.

If a user considers to perform adjustments to the estimates
(e.g. for balances), this routine is the right place for it.

The implementation used here is generic, but has to be part of
the user codes, because of the imported modules and because
one might want to adapt it.
A specific part is that in the example scaled ensemble perturbations
are used to represent B^1/2. On this basis we here compute the
estimated standard deviation for each field and the variance
in state vector format. If one uses other ways to represent B^1/2
one would replace this.

The call-back routine is the method prepost_3dvar_cb_pdaf of the
class Prepost3DVar.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (3dvar/offline)
* Later revisions - see repository log
"""
import numpy as np
import pyPDAF

from assim_pdaf_mod import AssimPDAF        # Assimilation variables
from parallel_pdaf_mod import Parallel      # Parallelization variables
from statevector_pdaf_mod import StateVector  # Statevector variables
from io_pdaf_mod import IOPDAF              # Output file operations
from covar_pdaf_mod import Covar            # Covariance operator matrix


class Prepost3DVar:
    """Pre- and poststep operations for 3D-Var

    Attributes
    ----------
    apm : AssimPDAF
        Assimilation variables
    pe : Parallel
        Parallelization variables
    sv : StateVector
        State vector information
    io : IOPDAF
        File operations
    covar : Covar
        Matrices for the covariance operations
    """

    def __init__(self, apm: AssimPDAF, pe: Parallel, sv: StateVector,
                 io: IOPDAF, covar: Covar) -> None:
        self.apm = apm
        self.pe = pe
        self.sv = sv
        self.io = io
        self.covar = covar

    def prepost_3dvar_cb_pdaf(self, step: int, dim_p: int, dim_ens: int, dim_ens_p: int,
                              dim_obs_p: int, state_p: np.ndarray, uinv: np.ndarray,
                              ens_p: np.ndarray, flag: int
                              ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Pre- and poststep operations for 3D-Var

        Parameters
        ----------
        step : int
            Current time step (negative for call after forecast)
        dim_p : int
            Process-local state dimension
        dim_ens : int
            Size of state ensemble
        dim_ens_p : int
            Process-local size of ensemble
        dim_obs_p : int
            Process-local dimension of observation vector
        state_p : ndarray
            Process-local forecast/analysis state
        uinv : ndarray
            Inverse of matrix U (not used)
        ens_p : ndarray
            Process-local state ensemble, shape (dim_p, dim_ens)
        flag : int
            PDAF status flag

        Returns
        -------
        state_p, uinv, ens_p
        """
        pe = self.pe
        sfields = self.sv.sfields
        dim_cvec = self.apm.dim_cvec
        Vmat_p = self.covar.Vmat_p

        # **********************
        # *** INITIALIZATION ***
        # **********************

        if step == 0:
            anastr = 'ini'
            info = 'Analyze initial state for 3D-Var'
        elif step < 0:
            anastr = 'for'
            info = 'Analyze forecasted state for 3D-Var'
        else:
            anastr = 'ana'
            info = 'Analyze and write assimilated state for 3D-Var'

        if pe.myproc_assim == 0:
            print('model-PDAF     ' + info)


        # **************************************************************
        # *** Compute standard deviations from B^1/2 for each field  ***
        # **************************************************************

        # The columns of B^1/2 are scaled ensemble perturbations.
        # We compute the standard deviation from these perturbations
        # and correct for the scaling.

        ens_stddev = np.zeros(self.sv.n_fields)
        zerostate_p = np.zeros(dim_p)

        for j, sfield in enumerate(sfields):
            # Start and end index
            istart = sfield.off
            iend = sfield.off + sfield.dim

            zerostate_p[istart:iend], ens_stddev[j], pdaf_status = \
                pyPDAF.PDAF.diag_stddev(sfield.dim, dim_cvec,
                                        np.ascontiguousarray(zerostate_p[istart:iend]),
                                        np.asfortranarray(Vmat_p[istart:iend, :]),
                                        1, pe.COMM_assim)

        ens_stddev = ens_stddev * np.sqrt(float(dim_cvec - 1))

        # Output standard deviations
        if pe.myproc_assim == 0:
            print('model-PDAF      standard deviation of fields in B)')
            for j, sfield in enumerate(sfields):
                print(f"model-PDAF    {'stddev-' + anastr:>13s}    {sfield.name:>10s}  "
                      f'{ens_stddev[j]:12.4E}')

        # *** Compute variance in state vector format

        zerostate_p[:], variance_p, stddev_g, pdaf_status = \
            pyPDAF.PDAF.diag_variance(dim_p, dim_cvec, zerostate_p, Vmat_p, 0, 0, pe.COMM_assim)

        variance_p = variance_p * float(dim_cvec - 1)


        # ***************************************
        # *** Compute observation diagnostics ***
        # ***************************************

        # Compute statistics on deviation between observation and observed state
        # (only if observations are available, e.g. not at the initial time)
        if self.apm.do_omi_obsstats and pyPDAF.PDAFomi.diag_nobstypes(0) > 0:
            nobs, obsstats = pyPDAF.PDAFomi.diag_diffstats(0, 1 - pe.myproc_assim)


        # *******************
        # *** File output ***
        # *******************

        self.io.write_pdaf(step, dim_p, dim_ens, state_p, ens_p, variance_p)

        return state_p, uinv, ens_p
