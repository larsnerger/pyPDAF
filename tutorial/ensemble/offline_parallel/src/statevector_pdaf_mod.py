"""Building the state vector

This module provides variables & routines for
defining the state vector.

The module contains three routines
- **init_id** - initialize the variable `id`
- **init_sfields** - initialize the list `sfields`
- **setup_statevector** - generic routine controlling the initialization

The declarations of **FieldIds** and **StateField** as well as the
routines **init_id** and **init_sfields** might need to be
adapted to a particular modeling case.

Note: In contrast to the Fortran version, the field IDs start
from 0 because they are used as indices of the Python list
`sfields`. The offsets `off` are the same as in Fortran, so that
a field occupies `state_p[off : off+dim]`.

__Revision history:__
* 2026-11 - Python version of the PDAF tutorial code (ensemble/online)
* 2026-12 - Variant for the parallelized model (ensemble/offline_parallel)
* Later revisions - see repository log
"""
from dataclasses import dataclass

from mpi4py import MPI

import parallel_pdaf_mod as ppm      # Parallelization variables
import model_pdaf_mod as model       # Model variables


# *** Variables to handle multiple fields in the state vector ***

@dataclass
class FieldIds:
    """Indices of model fields in the state vector

    This should be adapted to the fields in the state vector -
    it serves to give each field a name
    """
    # +++ Specific part for 2D tutorial model
    fieldA: int = 0
    fieldB: int = 0
    # +++ End of specific part


@dataclass
class StateField:
    """Size and offset of a model field in the state vector

    This is generic, but one could extend this type to more variables
    """
    dim: int = 0             # size of field in state vector
    off: int = 0             # offset of field in state vector
    name: str = ''           # Name of field variable

    # +++ Specific part for 2D tutorial model
    fname: str = ''          # Name of field in output file (optional)
    # +++ End of specific part


# ---- The next variables usually do not need editing -----

# Variable holding field IDs in state vector
id = FieldIds()

# Number of fields in state vector
n_fields: int = 0

# List holding dimension and offset of each field
sfields: list[StateField] = []


def init_id() -> int:
    """Initialize the variable `id`

    The initialization of n_fields and of the IDs id.X
    in this routine should be adapted to the particular state vector.

    Returns
    -------
    n_fields : int
        Number of fields in state vector
    """

    # +++ Specific part for 2D tutorial model

    # Set total number of fields
    n_fields = 2

    # Set field IDs
    id.fieldA = 0
    id.fieldB = 1

    # +++ End of specific part

    return n_fields


def init_sfields() -> None:
    """Initialize the list `sfields`

    This routine initializes the sfields list with specifications
    of the fields in the state vector. It has to be adapted to
    the particular fields used in the state vector.
    """
    global sfields

    # *** Allocate ***

    sfields = [StateField() for _ in range(n_fields)]

    # *****************************************************
    # *** Specify sfields entry for each field variable ***
    # *****************************************************

    # +++ Specific part for 2D tutorial model

    # fieldA
    sfields[id.fieldA].dim = model.nx_p * model.ny
    sfields[id.fieldA].name = 'fieldA'
    sfields[id.fieldA].fname = 'A'

    # fieldB
    sfields[id.fieldB].dim = model.nx_p * model.ny
    sfields[id.fieldB].name = 'fieldB'
    sfields[id.fieldB].fname = 'B'

    # +++ End of specific part


def setup_statevector(screen: int) -> tuple[int, int]:
    """Initialize the state vector

    This routine is generic. Case-specific adaptions should only
    be done in the routines init_id and init_sfields.

    Parameters
    ----------
    screen : int
        Verbosity flag

    Returns
    -------
    dim_state : int
        Global dimension of state vector
    dim_state_p : int
        Process-local dimension of state vector
    """
    global n_fields

    # ***********************************
    # *** Initialize the state vector ***
    # ***********************************

    # *** Initialize variable `id` ***

    n_fields = init_id()

    # *** Initialize list `sfields` ***

    # Case-specific initialization
    init_sfields()

    # Generic initialization of field offsets in state vector
    sfields[0].off = 0
    for i in range(1, n_fields):
        sfields[i].off = sfields[i-1].off + sfields[i-1].dim

    # *** Set state vector dimension ***

    dim_state_p = sum(sfield.dim for sfield in sfields)


    # *** Get global state dimension ***
    comm_model = MPI.Comm.f2py(ppm.COMM_model)
    dim_state = comm_model.allreduce(dim_state_p, op=MPI.SUM)

    # *** Write information about the state vector ***

    if ppm.task_id == 1:
        if ppm.myproc_model == 0:
            print('\nmodel-PDAF  *** Setup of state vector ***')
            print(f'model-PDAF   --- Number of fields in state vector:{n_fields:5d}')
            print(f"model-PDAF{'proc.':>7s}   ID    variable     dimension      offset")

        if (ppm.myproc_model == 0 and screen <= 2) or screen > 2:
            for i, sfield in enumerate(sfields):
                print(f'model-PDAF{ppm.myproc_model:6d}  {i:4d}    {sfield.name:>10s}  '
                      f'{sfield.dim:10d}  {sfield.off:10d}')

        if ppm.nproc_model > 1:
            if screen > 2 or ppm.myproc_model == 0:
                print(f'model-PDAF  PE {ppm.myproc_model:4d}  process-local full state '
                      f'dimension: {dim_state_p:10d}')
        if ppm.myproc_model == 0:
            print(f'model-PDAF  Global state dimension: {dim_state:10d}')

    MPI.Comm.f2py(ppm.COMM_ens).Barrier()

    return dim_state, dim_state_p
