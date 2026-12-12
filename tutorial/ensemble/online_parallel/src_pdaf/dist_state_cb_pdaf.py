"""Initialize model fields from state vector

User-supplied call-back routine for PDAF.

Used in all DA methods.

During the forecast phase of the filter this routine is called from
pyPDAF.init_forecast or pyPDAF.assimilate supplying a model state, which
has to be integrated. The routine has to initialize the fields of the
model (typically available through a module) from the state vector
provided by PDAF.

The routine is executed by each process that is
participating in the model integrations.

__Revision history:__
* 2026-11 - Python version of the PDAF tutorial code (ensemble/online)
* 2026-12 - Variant for the parallelized model (ensemble/online_parallel)
* Later revisions - see repository log
"""
import numpy as np

import statevector_pdaf_mod as sv    # State vector variables
import model_pdaf_mod as model       # Model variables


def dist_state_cb_pdaf(dim_p: int, state_p: np.ndarray) -> np.ndarray:
    """Distribute the state vector to the model fields

    Parameters
    ----------
    dim_p : int
        Process-local state dimension
    state_p : ndarray
        Process-local state vector

    Returns
    -------
    state_p : ndarray
        Process-local state vector
    """

    # *************************************************
    # *** Initialize model fields from state vector ***
    # *** for process-local model domain            ***
    # *************************************************

    # +++ Note on ordering:
    # +++ The state vector stores the fields column by column
    # +++ (y-index running fastest, see coll_state_cb_pdaf).
    # +++ The assignment with [:, :] changes the model fields in place.

    # +++ Specific part for 2D tutorial model

    # FieldA
    sfield = sv.sfields[sv.id.fieldA]
    model.fieldA_p[:, :] = state_p[sfield.off : sfield.off + sfield.dim].reshape(
        (model.ny, model.nx_p), order='F')

    # FieldB
    sfield = sv.sfields[sv.id.fieldB]
    model.fieldB_p[:, :] = state_p[sfield.off : sfield.off + sfield.dim].reshape(
        (model.ny, model.nx_p), order='F')

    # +++ End of specific part

    return state_p
