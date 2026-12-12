"""Timing and clean-up of PDAF

This routine prints the memory and timing information of PDAF
and finalizes PDAF (including MPI if it was initialized by PDAF).

Since the model calls this routine without arguments, the DASystem
object is taken from the module variable `das` of init_pdaf.

The routine is generic.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (ensemble/online)
* Later revisions - see repository log
"""
import numpy as np
import pyPDAF

import init_pdaf as init_pdaf_mod    # Holds the objects of the DA system (das)


def finalize_pdaf() -> None:
    """Finalize PDAF"""

    # Objects of the DA system (created by init_pdaf)
    das = init_pdaf_mod.das

    # *** Show globally allocated memory for PDAF ***
    pyPDAF.PDAF.print_info(11)

    # *** Print PDAF timings onto screen ***
    if das.pe.myproc_ens == 0:
        pyPDAF.PDAF.print_info(3)

    # *** Release arrays initialized in init_pdaf ***
    das.apm.coords_p = np.zeros((0, 0), order='F')
    das.apm.local_map = np.zeros(0, dtype=np.intc)

    # *** Deallocate PDAF arrays (and finalize MPI if initialized by PDAF) ***
    pyPDAF.PDAF.finalize()
