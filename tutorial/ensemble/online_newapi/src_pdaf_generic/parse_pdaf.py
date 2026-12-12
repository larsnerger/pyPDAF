"""Command line parser

This module provides the routine `parse`, which takes the role of
the routine PDAF_parse in the Fortran version of the tutorial.
It searches the command line for an option '-handle value'
and returns the value converted to the type of the default value.

The module is generic.

__Revision history:__
* 2026-11 - Python version of the PDAF tutorial code (ensemble/online)
* Later revisions - see repository log
"""
import sys
import typing

T = typing.TypeVar('T', bool, int, float, str)


def parse(handle: str, value: T) -> T:
    """Parse a command line option

    Parameters
    ----------
    handle : str
        Name of the option (the command line uses '-handle')
    value : bool, int, float or str
        Default value. It is returned if the option is not
        specified. Its type defines the type of the result.
        For logical values, 'T', 'true', '.true.' (any case)
        are interpreted as True, everything else as False.

    Returns
    -------
    value : bool, int, float or str
        The parsed or default value
    """
    args = sys.argv[1:]
    for str1, str2 in zip(args[:-1], args[1:]):
        if str1 == '-' + handle:
            if isinstance(value, bool):
                value = str2.strip().lower() in ('t', 'true', '.true.', 'y', 'yes', '1')
            elif isinstance(value, int):
                value = int(str2)
            elif isinstance(value, float):
                value = float(str2)
            else:
                value = str2
    return value
