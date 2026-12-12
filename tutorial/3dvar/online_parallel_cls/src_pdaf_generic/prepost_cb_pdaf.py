"""User-defined Pre/Poststep routine for PDAF

User-supplied call-back routine for PDAF.

Used in all DA methods.

The routine is called before and after the analysis step.

The routine provides full access to the state estimate and the
state ensemble to the user. Thus, user-controlled pre- and
poststep operations can be performed here. For example the
forecast and the analysis states and ensemble covariance matrix
can be analyzed, e.g. by computing the estimated variances.
Further, statistics comparing the state estimate with the
assimilated observations can be computed here.

If a user considers to perform adjustments to the estimates
(e.g. for balances), this routine is the right place for it.

The call-back routine is the method prepost_cb_pdaf of the
class Prepost.

The implementation used here is generic, but has to be part of
the user codes, because of the imported modules and because
one might want to adapt it.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (ensemble/offline)
* Later revisions - see repository log
"""
import numpy as np
import pyPDAF

from assim_pdaf_mod import AssimPDAF        # Assimilation variables
from parallel_pdaf_mod import Parallel      # Parallelization variables
from statevector_pdaf_mod import StateVector  # Statevector variables
from io_pdaf_mod import IOPDAF              # Output file operations


class Prepost:
    """Pre- and poststep operations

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
    """

    def __init__(self, apm: AssimPDAF, pe: Parallel, sv: StateVector,
                 io: IOPDAF) -> None:
        self.apm = apm
        self.pe = pe
        self.sv = sv
        self.io = io

    def prepost_cb_pdaf(self, step: int, dim_p: int, dim_ens: int, dim_ens_p: int,
                        dim_obs_p: int, state_p: np.ndarray, uinv: np.ndarray,
                        ens_p: np.ndarray, flag: int
                        ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Pre- and poststep operations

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
            (The array 'state_p' is generally not initialized in the case of SEIK.
            It can be used freely here.)
        uinv : ndarray
            Inverse of matrix U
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

        # **********************
        # *** INITIALIZATION ***
        # **********************

        if step == 0:
            anastr = 'ini'
            info = 'Analyze initial state ensemble'
        elif step < 0:
            anastr = 'for'
            info = 'Analyze and write forecasted state ensemble'
        else:
            anastr = 'ana'
            info = 'Analyze and write assimilated state ensemble'

        if pe.myproc_assim == 0:
            print('model-PDAF     ' + info)


        # *****************************************
        # *** Compute and display diagnostics   ***
        # *****************************************

        # *** Compute ensemble mean and standard deviation
        # *** (=RMS errors according to sampled covar matrix)

        ens_stddev = np.zeros(self.sv.n_fields)

        # Compute ensemble deviation and mean separately
        # for each field in the state vector
        for j, sfield in enumerate(sfields):
            # Start and end index
            istart = sfield.off
            iend = sfield.off + sfield.dim

            state_p[istart:iend], ens_stddev[j], pdaf_status = \
                pyPDAF.PDAF.diag_stddev(sfield.dim, dim_ens,
                                        np.ascontiguousarray(state_p[istart:iend]),
                                        np.asfortranarray(ens_p[istart:iend, :]),
                                        1, pe.COMM_assim)

        # Output ensemble standard deviations
        if pe.myproc_assim == 0:
            print('model-PDAF      Ensemble standard deviation (estimated RMS error)')
            for j, sfield in enumerate(sfields):
                print(f"model-PDAF    {'stddev-' + anastr:>13s}    {sfield.name:>10s}  "
                      f'{ens_stddev[j]:12.4E}')

        # *** Compute ensemble variance in state vector format

        state_p[:], variance_p, stddev_g, pdaf_status = \
            pyPDAF.PDAF.diag_variance(dim_p, dim_ens, state_p, ens_p, 0, 0, pe.COMM_assim)


        # ***************************************
        # *** Compute observation diagnostics ***
        # ***************************************

        # Compute statistics on deviation between observation and observed ensemble
        # (only if observations are available, e.g. not at the initial time)
        if self.apm.do_omi_obsstats and pyPDAF.PDAFomi.diag_nobstypes(0) > 0:
            nobs, obsstats = pyPDAF.PDAFomi.diag_diffstats(0, 1 - pe.myproc_assim)


        # *******************
        # *** File output ***
        # *******************

        self.io.write_pdaf(step, dim_p, dim_ens, state_p, ens_p, variance_p)

        return state_p, uinv, ens_p
