"""Interface routine to call initialization of parallelization for PDAF for online coupling

This variant is for online coupling with a model that is not parallelized.
Thus there are no MPI operations in the model code.

This routine calls the parallelization routine for PDAF, which
initializes the communicators for handling the ensemble and the
analysis step of the data assimilation.

The parallelization variables returned from the PDAF initialization
routine are stored in an object of the class Parallel (module
parallel_pdaf_mod) so that they can be used in the different
user-provided routines.

Since the model calls this routine without using a return value,
the object is stored in the module variable `pe` of this module,
from where init_pdaf takes it. (It is also returned.)

The routine is generic, but has to be part of the user code
because it uses the class Parallel.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (ensemble/online)
* Later revisions - see repository log
"""
# Importing pyPDAF first sets mpi4py.rc.initialize=False. Thus MPI is
# initialized by PDAF in pyPDAF.init_parallel and not when importing
# mpi4py.MPI
import pyPDAF
from mpi4py import MPI

from parallel_pdaf_mod import Parallel   # PDAF parallelization variables
from parse_pdaf import parse             # Command line parser

# Parallelization variables (set by init_parallel_pdaf)
pe: Parallel = Parallel()


def init_parallel_pdaf(screen: int) -> Parallel:
    """Initialize the ensemble parallelization

    Parameters
    ----------
    screen : int
        Whether screen information is shown

    Returns
    -------
    pe : Parallel
        Parallelization variables (also stored in the module variable pe)
    """
    global pe

    pe = Parallel()

    # Parse ensemble size
    dim_ens = parse('dim_ens', 1)

    # Set number of model tasks for fully-parallel mode
    pe.n_modeltasks = dim_ens

    # Input communicator holding all processes of the ensemble.
    # It is only used if MPI is already initialized; otherwise
    # PDAF initializes MPI and uses MPI_COMM_WORLD.
    comm_in = MPI.COMM_WORLD.py2f() if MPI.Is_initialized() else 0

    # Initialize ensemble parallelization
    (pe.n_modeltasks, pe.COMM_model, pe.myproc_model, pe.nproc_model,
     pe.COMM_assim, pe.myproc_assim, pe.nproc_assim, pe.task_id) = \
        pyPDAF.init_parallel(screen, 0, 1, dim_ens, pe.n_modeltasks, comm_in)

    # *** Initialize process information on MPI_COMM_WORLD ***
    pe.COMM_ens = MPI.COMM_WORLD.py2f()
    pe.nproc_ens = MPI.COMM_WORLD.Get_size()
    pe.myproc_ens = MPI.COMM_WORLD.Get_rank()

    return pe
