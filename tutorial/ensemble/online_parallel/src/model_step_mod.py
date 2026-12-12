"""Time stepping loop of tutorial model

Time stepping for simple parallelized 2D tutorial model.

Each time step the field is shifted by one grid
point in the vertical direction (first array index).
Since the domain is decomposed in the x-direction, the
time stepping does not require communication.

__Revision history:__
* 2026-12 - Python version of the PDAF tutorial code (ensemble/online_parallel)
* Later revisions - see repository log
"""
import numpy as np

import model_mod                # Model variables
import model_parallel_mod       # Model parallelization variables
from model_io_mod import io_write_sngl


def stepping() -> None:
    """Perform the time stepping"""

    myproc_world = model_parallel_mod.myproc_world

    if model_mod.use_pdaf:
        from assimilate_pdaf import assimilate_pdaf

    # ****************
    # *** STEPPING ***
    # ****************

    if myproc_world == 0:
        print(' MODEL INTEGRATION')

    for step in range(1, model_mod.total_steps + 1):

        if myproc_world == 0:
            print(' step', step)

        # *** Time step: Shift fields vertically ***
        # A periodic boundary condition is applied: the field values
        # from the upper boundary are inserted at the lower one.
        # The assignment with [:, :] changes the values in place.

        model_mod.fieldA_p[:, :] = np.roll(model_mod.fieldA_p, 1, axis=0)
        model_mod.fieldB_p[:, :] = np.roll(model_mod.fieldB_p, 1, axis=0)

        if not model_mod.use_pdaf:
            # *** Write current fields into files ***
            io_write_sngl(step, f'fieldA_step{step:02d}.txt', model_mod.fieldA_p)
            io_write_sngl(step, f'fieldB_step{step:02d}.txt', model_mod.fieldB_p)

        if model_mod.use_pdaf:
            assimilate_pdaf()
