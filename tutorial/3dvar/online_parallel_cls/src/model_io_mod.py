"""Module for file operations in 2D tutorial model

This module provides functionality to read and write
text files for the parallelized 2-dimensional tutorial model.

__Revision history:__
* 2026-12 - Python version of the PDAF tutorial code (ensemble/online_parallel)
* Later revisions - see repository log
"""
import numpy as np

import model_mod                # Model variables
import model_parallel_mod       # Model parallelization variables


def io_write_sngl(step: int, filename: str, field_p: np.ndarray) -> None:
    """Write a field into a text file

    Routine to write a specific field at one time step.
    Each call generates a single file. The global field is
    gathered on process 0, which writes the file.

    Parameters
    ----------
    step : int
        Model time step
    filename : str
        Name of output file
    field_p : ndarray
        Decomposed model field, shape (ny, nx_p)
    """
    nx, ny = model_mod.nx, model_mod.ny
    comm = model_parallel_mod.COMM_2Dmodel

    # *** Gather global field on process 0

    # +++ Note on ordering:
    # +++ The sub-domains are blocks of columns. To gather them
    # +++ with MPI as contiguous memory, we send the transposed
    # +++ fields (shape (nx_p, ny)), which corresponds to the
    # +++ column-major storage of the Fortran version.

    field_t = np.zeros((nx, ny)) if comm.Get_rank() == 0 else None
    comm.Gather(np.ascontiguousarray(field_p.T), field_t, root=0)

    # *** Write file on process 0

    if model_parallel_mod.myproc_world == 0:
        np.savetxt(filename, field_t.T)


def io_read_sngl(filename: str, field_p: np.ndarray) -> None:
    """Read a field from a text file

    Each process reads the global field and initializes
    its process-local part. The field is filled in place.

    Parameters
    ----------
    filename : str
        Name of input file
    field_p : ndarray
        Decomposed model field, shape (ny, nx_p)
    """
    offset_x_p = model_mod.offset_x_p

    # *** Read global field

    field = np.loadtxt(filename)

    # Initialize process-local part of model field

    field_p[:, :] = field[:, offset_x_p : offset_x_p + model_mod.nx_p]
