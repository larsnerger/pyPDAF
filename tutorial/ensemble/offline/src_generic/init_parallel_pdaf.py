"""Interface routine to call initialization of parallelization for PDAF for offline coupling

This routine calls the parallelization routine for PDAF, which
initializes the communicators for handling the analysis step
of the data assimilation.

The parallelization variables returned from the PDAF initialization
routine are stored in the module parallel_pdaf_mod so that they can
be used in the different user-provided routines.

This variant is for the offline mode of PDAF.

The routine is generic, but has to be part of the user code
because it uses the module parallel_pdaf_mod.

__Revision history:__
* 2026-12 - Python version of the PDAF tutorial code (ensemble/offline)
* Later revisions - see repository log
"""
# Importing pyPDAF first sets mpi4py.rc.initialize=False. Thus MPI is
# initialized by PDAF in pyPDAF.init_parallel and not when importing
# mpi4py.MPI
import pyPDAF
from mpi4py import MPI

import parallel_pdaf_mod as ppm      # PDAF parallelization variables


def init_parallel_pdaf(screen: int) -> None:
    """Initialize the parallelization for the offline mode

    Parameters
    ----------
    screen : int
        Whether screen information is shown
    """

    # Set number of model tasks for offline mode
    ppm.n_modeltasks = 1

    # Input communicator holding all processes.
    # It is only used if MPI is already initialized; otherwise
    # PDAF initializes MPI and uses MPI_COMM_WORLD.
    comm_in = MPI.COMM_WORLD.py2f() if MPI.Is_initialized() else 0

    # Initialize parallelization
    (ppm.n_modeltasks, ppm.COMM_model, ppm.myproc_model, ppm.nproc_model,
     ppm.COMM_assim, ppm.myproc_assim, ppm.nproc_assim, ppm.task_id) = \
        pyPDAF.init_parallel(screen, 0, 0, 0, ppm.n_modeltasks, comm_in)

    # Initialize variables for all processes as they are used in some routines
    ppm.COMM_ens = ppm.COMM_model
    ppm.myproc_ens = ppm.myproc_model
    ppm.nproc_ens = ppm.nproc_model
