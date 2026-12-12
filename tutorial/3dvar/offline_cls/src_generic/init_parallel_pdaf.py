"""Interface routine to call initialization of parallelization for PDAF for offline coupling

This routine calls the parallelization routine for PDAF, which
initializes the communicators for handling the analysis step
of the data assimilation.

The parallelization variables returned from the PDAF initialization
routine are stored in an object of the class Parallel (module
parallel_pdaf_mod) so that they can be used in the different
user-provided routines.

This variant is for the offline mode of PDAF.

The routine is generic, but has to be part of the user code
because it uses the class Parallel.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (ensemble/offline)
* Later revisions - see repository log
"""
# Importing pyPDAF first sets mpi4py.rc.initialize=False. Thus MPI is
# initialized by PDAF in pyPDAF.init_parallel and not when importing
# mpi4py.MPI
import pyPDAF
from mpi4py import MPI

from parallel_pdaf_mod import Parallel   # PDAF parallelization variables


def init_parallel_pdaf(screen: int) -> Parallel:
    """Initialize the parallelization for the offline mode

    Parameters
    ----------
    screen : int
        Whether screen information is shown

    Returns
    -------
    pe : Parallel
        Parallelization variables
    """

    pe = Parallel()

    # Set number of model tasks for offline mode
    pe.n_modeltasks = 1

    # Input communicator holding all processes.
    # It is only used if MPI is already initialized; otherwise
    # PDAF initializes MPI and uses MPI_COMM_WORLD.
    comm_in = MPI.COMM_WORLD.py2f() if MPI.Is_initialized() else 0

    # Initialize parallelization
    (pe.n_modeltasks, pe.COMM_model, pe.myproc_model, pe.nproc_model,
     pe.COMM_assim, pe.myproc_assim, pe.nproc_assim, pe.task_id) = \
        pyPDAF.init_parallel(screen, 0, 0, 0, pe.n_modeltasks, comm_in)

    # Initialize variables for all processes as they are used in some routines
    pe.COMM_ens = pe.COMM_model
    pe.myproc_ens = pe.myproc_model
    pe.nproc_ens = pe.nproc_model

    return pe
