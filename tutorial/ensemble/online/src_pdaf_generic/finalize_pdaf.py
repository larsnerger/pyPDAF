"""Finalize PDAF

This routine calls routines for output on timing
and memory use, to deallocate PDAF-internal arrays,
and to finalize MPI if it was initialized by PDAF.

The routine is generic, but has to be part of the user code
because one might to use different outputs.

__Revision history:__
* 2026-11 - Python version of the PDAF tutorial code (ensemble/online)
* Later revisions - see repository log
"""
import numpy as np
import pyPDAF

import assim_pdaf_mod as apm         # Variables for assimilation
import parallel_pdaf_mod as ppm      # Parallelization


def finalize_pdaf() -> None:
    """Finalize PDAF"""

    # *** Show globally allocated memory for PDAF ***
    pyPDAF.PDAF.print_info(11)

    # *** Print PDAF timings onto screen ***
    if ppm.myproc_ens == 0:
        pyPDAF.PDAF.print_info(3)

    # *** Release arrays initialized in init_pdaf ***
    apm.coords_p = np.zeros((0, 0), order='F')
    apm.local_map = np.zeros(0, dtype=np.intc)

    # *** Deallocate PDAF arrays (and finalize MPI if initialized by PDAF) ***
    pyPDAF.PDAF.finalize()
