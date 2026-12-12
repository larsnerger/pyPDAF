"""Interface routine to call initialization of parallelization for PDAF for online coupling

This variant is for online coupling with a model that is not parallelized.
Thus there are no MPI operations in the model code.

This routine calls the parallelization routine for PDAF, which
initializes the communicators for handling the ensemble and the
analysis step of the data assimilation.

The parallelization variables returned from the PDAF initialization
routine are stored in variables of the module parallel_pdaf_mod
so that they can be used in the different user-provided routines.

The routine is generic, but has to be part of the user code
because it uses the module parallel_pdaf_mod.

__Revision history:__
* 2026-11 - Python version of the PDAF tutorial code (ensemble/online)
* Later revisions - see repository log
"""
# Importing pyPDAF first sets mpi4py.rc.initialize=False. Thus MPI is
# initialized by PDAF in pyPDAF.init_parallel and not when importing
# mpi4py.MPI
import pyPDAF
from mpi4py import MPI

import parallel_pdaf_mod as ppm      # PDAF parallelization variables
from parse_pdaf import parse         # Command line parser


def init_parallel_pdaf(screen: int) -> None:
    """Initialize the ensemble parallelization

    Parameters
    ----------
    screen : int
        Whether screen information is shown
    """

    # Parse ensemble size
    dim_ens = parse('dim_ens', 1)

    # Set number of model tasks for fully-parallel mode
    ppm.n_modeltasks = dim_ens

    # Input communicator holding all processes of the ensemble.
    # It is only used if MPI is already initialized; otherwise
    # PDAF initializes MPI and uses MPI_COMM_WORLD.
    comm_in = MPI.COMM_WORLD.py2f() if MPI.Is_initialized() else 0

    # Initialize ensemble parallelization
    (ppm.n_modeltasks, ppm.COMM_model, ppm.myproc_model, ppm.nproc_model,
     ppm.COMM_assim, ppm.myproc_assim, ppm.nproc_assim, ppm.task_id) = \
        pyPDAF.init_parallel(screen, 0, 1, dim_ens, ppm.n_modeltasks, comm_in)

    # *** Initialize process information on MPI_COMM_WORLD ***
    ppm.COMM_ens = MPI.COMM_WORLD.py2f()
    ppm.nproc_ens = MPI.COMM_WORLD.Get_size()
    ppm.myproc_ens = MPI.COMM_WORLD.Get_rank()
