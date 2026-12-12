"""Set number of local analysis domains

User-supplied call-back routine for PDAF.

Used in domain-localized filters and the 3DEnVar
and hybrid 3DVAR.

The routine is called in PDAF at the beginning of
the analysis step before the loop through all local
analysis domains. It has to set the number of local
analysis domains for the process-local domain.

The call-back routine is the method init_n_domains_cb_pdaf
of the class InitNDomains.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (ensemble/offline)
* Later revisions - see repository log
"""
from assim_pdaf_mod import AssimPDAF # Variables for assimilation


class InitNDomains:
    """Provide the number of local analysis domains

    Attributes
    ----------
    apm : AssimPDAF
        Assimilation variables
    """

    def __init__(self, apm: AssimPDAF) -> None:
        self.apm = apm

    def init_n_domains_cb_pdaf(self, step: int, n_domains_p: int) -> int:
        """Return the number of local analysis domains

        Parameters
        ----------
        step : int
            Current time step
        n_domains_p : int
            Process-local number of analysis domains (not initialized on input)

        Returns
        -------
        n_domains_p : int
            Process-local number of analysis domains
        """

        # ************************************
        # *** Initialize number of domains ***
        # ************************************

        n_domains_p = self.apm.n_local_domains

        return n_domains_p
