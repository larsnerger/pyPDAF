"""Module for ensemble parallelization

This module provides the class Parallel holding the variables
for the MPI parallelization to be shared between model-related
routines. These are the variables typically used in the user code,
while a parallelized model has its own set of variables.

The communicators are stored as Fortran integer handles, which is
the form used by pyPDAF. An mpi4py communicator object can be obtained
with `MPI.Comm.f2py(handle)`.

The module is generic, but has to be part of the user code
to provide the freedom to adapt it.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (ensemble/offline)
* Later revisions - see repository log
"""
from dataclasses import dataclass


@dataclass
class Parallel:
    """Parallelization variables that can be used in the user code

    An instance is created by init_parallel_pdaf and passed to
    all objects that need the parallelization information.
    """

    # Variables for each model task
    COMM_model: int = 0         # MPI communicator for model tasks
    myproc_model: int = 0       # Process rank in COMM_model
    nproc_model: int = 1        # Number of processes in COMM_model

    # Variables describing all processes involved in model integrations
    COMM_ens: int = 0           # Joint communicator for entire ensemble
    myproc_ens: int = 0         # Rank in COMM_ens
    nproc_ens: int = 1          # Size of COMM_ens

    # Variables describing the processes involved in the analysis step
    COMM_assim: int = 0         # MPI communicator for processes in analysis step
    myproc_assim: int = 0       # Process rank in COMM_assim
    nproc_assim: int = 1        # Number of processes in COMM_assim

    # Additional variables for use with PDAF
    n_modeltasks: int = 1       # Number of parallel model tasks
    task_id: int = 1            # Index of my model task (1,...,n_modeltasks)
