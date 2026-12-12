"""Main driver for PDAF offline program

This is the main program for the PDAF assimilation
program in offline coupled mode using pyPDAF.

In the offline mode, the ensemble integrations are performed
in a separate model program and the forecasted ensemble can
be read from files. After initializing the ensemble information
by reading model outputs, a single analysis step is performed.
Subsequently, the analysis ensemble can be written to files
that can be used to initialize another ensemble forecast.

Using a parallelization with domain-decomposition, the offline
mode can be used to perform assimilation with domain-decomposed
models. Alternatively one can just split each field in the state
vector into parts of approximately equal size.

This file is generic and usually does not need any changes when
implementing the offline data assimilation for a specific model.

The code structure follows the Fortran tutorial in PDAF
(tutorial/ensemble/offline):
* src/         - case-specific user code for PDAF
* src_generic/ - generic user code for PDAF

Run, e.g., with
    python main.py -dim_ens 9 -filtertype 7 -write_ens T

__Revision history:__
* 2026-12 - Python version of the PDAF tutorial code (ensemble/offline)
* Later revisions - see repository log
"""
import os
import sys

# *** Make the modules in the source directories available ***
_basedir = os.path.dirname(os.path.abspath(__file__))
for _subdir in ('src_generic', 'src'):
    sys.path.insert(0, os.path.join(_basedir, _subdir))

import parallel_pdaf_mod as ppm                    # Parallelization
from init_parallel_pdaf import init_parallel_pdaf  # Initialize parallelization
from initialize_grid import initialize_grid        # Initialize model grid information
from init_pdaf import init_pdaf                    # Initialize PDAF
from assimilate_pdaf import assimilate_pdaf        # Perform analysis step
from finalize_pdaf import finalize_pdaf            # Finalize PDAF


def main() -> None:
    """Main program of the offline tutorial"""

    # *************************************************
    # *** Initialize MPI and communicators for PDAF ***
    # *************************************************

    init_parallel_pdaf(1)


    # ********************************
    # ***      INITIALIZATION      ***
    # ********************************

    # *** Initial Screen output ***
    if ppm.myproc_ens == 0:
        print('\n        +++++ PDAF offline mode +++++\n')
        print('         Data assimilation with PDAF')

        if ppm.nproc_ens > 1:
            print(f'\n        Running on {ppm.nproc_ens:4d} MPI processes\n')
        else:
            print('\n            Running on 1 process\n')
        print('\n')


    # *** Initialize model information ***
    # *** This should only be information on the model grid

    initialize_grid()


    # *******************************
    # ***      ASSIMILATION       ***
    # *******************************

    # *** Initialize PDAF ***

    init_pdaf()


    # *** Perform analysis ***

    if ppm.myproc_ens == 0:
        print('\n  PDAF offline mode: START ASSIMILATION')

    assimilate_pdaf()


    # ********************
    # *** Finishing up ***
    # ********************

    # *** Final screen output ***
    if ppm.myproc_ens == 0:
        print('\n PDAF offline mode: EXITED ASSIMILATION', flush=True)

    # *** Finalize PDAF - print memory and timing information
    finalize_pdaf()


if __name__ == '__main__':
    main()
