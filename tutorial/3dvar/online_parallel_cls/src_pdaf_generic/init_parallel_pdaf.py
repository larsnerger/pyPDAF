"""Interface routine to call initialization of parallelization for PDAF

This routine stores the parallelization information provided by the
model. Afterwards, it calls the parallelization routine for PDAF, which
initializes the communicators for handling the ensemble and the
analysis of the data assimilation. This overwrites the communicator
provided by the model by the ensemble configuration.

In the Fortran version, the model parallelization variables are
inout arguments. In Python, the revised values are returned and
the model stores them. The model communicator is handled as an
mpi4py communicator object, while pyPDAF uses Fortran integer
handles (conversion with py2f/f2py).

The parallelization variables returned from the PDAF initialization
routine are stored in an object of the class Parallel (module
parallel_pdaf_mod) so that they can be used in the different
user-provided routines.

Since the model calls this routine without using the Parallel object,
the object is stored in the module variable `pe` of this module,
from where init_pdaf takes it.

The routine is generic, but has to be part of the user code
because it uses the class Parallel.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (ensemble/online_parallel)
* Later revisions - see repository log
"""
import pyPDAF
from mpi4py import MPI

from parallel_pdaf_mod import Parallel   # PDAF parallelization variables
from parse_pdaf import parse             # Command line parser

# Parallelization variables (set by init_parallel_pdaf)
pe: Parallel = Parallel()


def init_parallel_pdaf(screen: int, model_comm: MPI.Intracomm, model_comm_rank: int,
                       model_comm_size: int) -> tuple[MPI.Intracomm, int, int]:
    """Initialize the ensemble parallelization

    Parameters
    ----------
    screen : int
        Whether screen information is shown
    model_comm : MPI.Intracomm
        Model MPI communicator (all processes doing model integrations)
    model_comm_rank : int
        Process rank in model_comm
    model_comm_size : int
        Number of processes in model_comm

    Returns
    -------
    model_comm : MPI.Intracomm
        Model MPI communicator for a single model task
    model_comm_rank : int
        Process rank in model_comm
    model_comm_size : int
        Number of processes in model_comm
    """
    global pe

    pe = Parallel()

    # Parse ensemble size
    dim_ens = parse('dim_ens', 1)

    # Set number of model tasks for fully-parallel mode
    pe.n_modeltasks = dim_ens

    # Store the parallelization variables provided by the model
    # At this point, they describe all processes doing model integrations
    pe.COMM_ens = model_comm.py2f()
    pe.myproc_ens = model_comm_rank
    pe.nproc_ens = model_comm_size

    # Initialize ensemble parallelization
    (pe.n_modeltasks, pe.COMM_model, pe.myproc_model, pe.nproc_model,
     pe.COMM_assim, pe.myproc_assim, pe.nproc_assim, pe.task_id) = \
        pyPDAF.init_parallel(screen, 0, 1, dim_ens, pe.n_modeltasks, pe.COMM_ens)

    # Return the revised parallelization variables to the model
    return MPI.Intracomm.f2py(pe.COMM_model), pe.myproc_model, pe.nproc_model
