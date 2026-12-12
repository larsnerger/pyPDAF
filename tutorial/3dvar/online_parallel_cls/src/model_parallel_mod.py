"""Module for model parallelization

This module provides variables for the MPI parallelization
of the tutorial model to be shared between model-related routines.

In addition, methods to initialize and finalize MPI are provided.

MPI is initialized by mpi4py when this module is imported
(`from mpi4py import MPI`). The communicator is stored as an
mpi4py communicator object.

__Revision history:__
* 2026-12 - Python version of the PDAF tutorial code (ensemble/online_parallel)
* Later revisions - see repository log
"""
from mpi4py import MPI

import model_mod                # Model variables (for use_pdaf)

# Basic variables for model state integrations
COMM_2Dmodel: MPI.Intracomm = MPI.COMM_WORLD   # MPI communicator for model tasks
nproc_2Dmodel: int = 1          # Number of processes in COMM_2Dmodel
myproc_2Dmodel: int = 0         # Process rank in COMM_2Dmodel
nproc_world: int = 1            # Number of processes in MPI_COMM_WORLD
myproc_world: int = 0           # Process rank in MPI_COMM_WORLD


def init_parallel() -> None:
    """Initialize MPI

    Routine to initialize the number of processes
    (nproc_world) and the rank of a process (myproc_world).
    The model is executed within the scope of the
    communicator COMM_2Dmodel. It is also initialized
    here together with its size (nproc_2Dmodel) and
    the rank of a process (myproc_2Dmodel) within COMM_2Dmodel.

    (MPI itself is already initialized by mpi4py when importing MPI.)
    """
    global COMM_2Dmodel, nproc_2Dmodel, myproc_2Dmodel, nproc_world, myproc_world

    nproc_world = MPI.COMM_WORLD.Get_size()
    myproc_world = MPI.COMM_WORLD.Get_rank()

    # Initialize model communicator, its size and the process rank
    # Here the same as for MPI_COMM_WORLD
    COMM_2Dmodel = MPI.COMM_WORLD
    nproc_2Dmodel = nproc_world
    myproc_2Dmodel = myproc_world

    if model_mod.use_pdaf:
        # Revise parallelization for ensemble assimilation
        # (In Fortran, the three variables are inout arguments.
        #  In Python they are returned.)
        from init_parallel_pdaf import init_parallel_pdaf
        COMM_2Dmodel, myproc_2Dmodel, nproc_2Dmodel = \
            init_parallel_pdaf(1, COMM_2Dmodel, myproc_2Dmodel, nproc_2Dmodel)


def finalize_parallel() -> None:
    """Finalize MPI"""

    MPI.COMM_WORLD.Barrier()
    MPI.Finalize()


def abort_parallel() -> None:
    """Abort MPI program"""

    MPI.COMM_WORLD.Abort(1)
