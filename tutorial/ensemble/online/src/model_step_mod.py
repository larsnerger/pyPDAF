"""Time stepping loop of tutorial model

Time stepping for simple 2D tutorial model.

Each time step the field is shifted by one grid
point in the vertical direction (first array index).

__Revision history:__
* 2026-11 - Python version of the PDAF tutorial code (ensemble/online)
* Later revisions - see repository log
"""
import numpy as np

import model_mod                # Model variables
from model_io_mod import io_write_sngl


def stepping() -> None:
    """Perform the time stepping"""

    if model_mod.use_pdaf:
        from assimilate_pdaf import assimilate_pdaf

    # ****************
    # *** STEPPING ***
    # ****************

    print(' MODEL INTEGRATION')

    for step in range(1, model_mod.total_steps + 1):

        print(' step', step)

        # *** Time step: Shift fields vertically ***
        # A periodic boundary condition is applied: the field values
        # from the upper boundary are inserted at the lower one.
        # The assignment with [:, :] changes the values in place.

        model_mod.fieldA[:, :] = np.roll(model_mod.fieldA, 1, axis=0)
        model_mod.fieldB[:, :] = np.roll(model_mod.fieldB, 1, axis=0)

        if not model_mod.use_pdaf:
            # *** Write current fields into files ***
            io_write_sngl(step, f'fieldA_step{step:02d}.txt', model_mod.fieldA)
            io_write_sngl(step, f'fieldB_step{step:02d}.txt', model_mod.fieldB)

        if model_mod.use_pdaf:
            assimilate_pdaf()
