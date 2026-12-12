"""Main driver for PDAF tutorial

This is a simple model program to demonstrate the
fully-parallel implementation of the online mode of PDAF
using pyPDAF.

The simple model has a 2-dimensional grid with two model
fields (fieldA and fieldB). The initial state is read from
files. The time stepping consists in shifting the fields
vertically (in the direction of the first array index)
by one grid point per time step. A periodic boundary condition
is applied by inserting the field from the upper boundary into
the lower one.

The code structure follows the Fortran tutorial in PDAF
(tutorial/ensemble/online):
* src/              - the model
* src_pdaf/         - case-specific user code for PDAF
* src_pdaf_generic/ - generic user code for PDAF

Run, e.g., with
    mpiexec -n 9 python main.py -dim_ens 9 -filtertype 7
Use '-use_pdaf F' to run the model without data assimilation.

__Revision history:__
* 2026-11 - Python version of the PDAF tutorial code (ensemble/online)
* Later revisions - see repository log
"""
import os
import sys

# *** Make the modules in the source directories available ***
_basedir = os.path.dirname(os.path.abspath(__file__))
for _subdir in ('src_pdaf_generic', 'src_pdaf', 'src'):
    sys.path.insert(0, os.path.join(_basedir, _subdir))

import model_mod                     # Model variables
from model_init_mod import initialize   # Model initialization
from model_step_mod import stepping     # Model integration
from model_post_mod import postprocess  # Model post-processing


def main() -> None:
    """Main program of the tutorial"""

    # ********************************
    # ***      INITIALIZATION      ***
    # ********************************

    # *** Check whether to run with PDAF (corresponds to -DUSE_PDAF) ***
    args = sys.argv[1:]
    for str1, str2 in zip(args[:-1], args[1:]):
        if str1 == '-use_pdaf':
            model_mod.use_pdaf = str2.lower() in ('t', 'true', '.true.', 'y', 'yes', '1')

    if model_mod.use_pdaf:
        # Add parallelization for ensemble integration
        from init_parallel_pdaf import init_parallel_pdaf
        init_parallel_pdaf(1)

    # *** Initial Screen output ***
    print('\n          +++++ PDAF tutorial - online mode +++++\n')
    print('             2D model with 2 fields')
    print('\n')

    # *** Initialize model ***
    initialize()


    # *****************************
    # ***      Integration      ***
    # *****************************

    # *** Perform integration ***
    stepping()


    # **************************
    # ***      Clean up      ***
    # **************************

    # Clean up model fields
    postprocess()


if __name__ == '__main__':
    main()
