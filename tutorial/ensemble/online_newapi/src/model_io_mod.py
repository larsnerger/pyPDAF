"""Module for file operations in 2D tutorial model

This module provides functionality to read and write
text files for the 2-dimensional tutorial model.

__Revision history:__
* 2026-11 - Python version of the PDAF tutorial code (ensemble/online)
* Later revisions - see repository log
"""
import numpy as np


def io_write_sngl(step: int, filename: str, field: np.ndarray) -> None:
    """Write a field into a text file

    Routine to write a specific field at one time step.
    Each call generates a single file.

    Parameters
    ----------
    step : int
        Model time step
    filename : str
        Name of output file
    field : ndarray
        Model field, shape (ny, nx)
    """

    # *** Write file
    np.savetxt(filename, field)


def io_read_sngl(filename: str, field: np.ndarray) -> None:
    """Read a field from a text file

    The field is filled in place.

    Parameters
    ----------
    filename : str
        Name of input file
    field : ndarray
        Model field, shape (ny, nx)
    """

    # *** Read field
    field[:, :] = np.loadtxt(filename)
