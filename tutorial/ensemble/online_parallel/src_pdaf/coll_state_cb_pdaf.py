"""Initialize state vector from model fields

User-supplied call-back routine for PDAF.

Used by all DA methods.

This routine is called during the forecast phase from PDAF
after the propagation of each ensemble member.
The supplied state vector has to be initialized from the model fields
(typically accessible via a module).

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


def coll_state_cb_pdaf(dim_p: int, state_p: np.ndarray) -> np.ndarray:
    """Collect the state vector from the model fields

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
    # *** Initialize state vector from model fields ***
    # *** for process-local model domain            ***
    # *************************************************

    # +++ Note on ordering:
    # +++ The fields have the shape (ny, nx_p). As in the Fortran
    # +++ tutorial, the state vector stores them column by column,
    # +++ i.e. the y-index runs fastest. This is obtained with
    # +++ ravel(order='F').

    # +++ Specific part for 2D tutorial model

    # FieldA
    sfield = sv.sfields[sv.id.fieldA]
    state_p[sfield.off : sfield.off + sfield.dim] = model.fieldA_p.ravel(order='F')

    # FieldB
    sfield = sv.sfields[sv.id.fieldB]
    state_p[sfield.off : sfield.off + sfield.dim] = model.fieldB_p.ravel(order='F')

    # +++ End of specific part

    return state_p
