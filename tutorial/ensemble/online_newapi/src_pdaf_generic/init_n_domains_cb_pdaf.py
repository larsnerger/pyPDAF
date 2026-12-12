"""Set number of local analysis domains

User-supplied call-back routine for PDAF.

Used in domain-localized filters and the 3DEnVar
and hybrid 3DVAR.

The routine is called in PDAF at the beginning of
the analysis step before the loop through all local
analysis domains. It has to set the number of local
analysis domains for the process-local domain.

This routine can be replaced by the generic routine
pyPDAF.PDAFlocal.pdaf_init_n_domains_cb, which returns the number
of domains set by PDAFlocal.set_coords_p in init_pdaf.

__Revision history:__
* 2026-11 - Python version of the PDAF tutorial code (ensemble/online)
* Later revisions - see repository log
"""
import assim_pdaf_mod as apm         # Variables for assimilation


def init_n_domains_cb_pdaf(step: int, n_domains_p: int) -> int:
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

    n_domains_p = apm.n_local_domains

    return n_domains_p
