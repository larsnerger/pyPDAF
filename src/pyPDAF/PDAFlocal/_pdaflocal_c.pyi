# pylint: disable=unused-argument
"""Stub file for PDAFlocal module
"""
import numpy as np

def set_indices(dim_l: int, map: np.ndarray) -> None:
    r"""Set index vector to map local state vector to global state vectors.

    This is called in the user-supplied function `py__init_dim_l_pdaf`.
    This function only sets the mapping for given domain index `domain_p`
    between local state vector and global state vector.
    Each element of map is an index of the global state vector. The index starts from 1.

    E.g., map[0] = 2 means that the first element of local state vector is the
    2rd element of the global state vector.

    Parameters
    ----------
    dim_l : int
        Dimension of local state vector
    map : ndarray[np.intc, dim=1]
        Index array for mapping between local and global state vector
        shape: (dim_l,)
    """

def set_increment_weights(dim_l: int, weights: np.ndarray) -> None:
    r"""Initialises a PDAF_internal local array of increment weights.

    This is called in the user-supplied function `py__init_dim_l_pdaf`.

    The weights are applied in in :func:`pyPDAF.PDAFlocal.l2g_cb` where the local state vector
    is weighted by given weights. These can e.g. be used to apply a vertical localisation.

    In vertical localization, the local state vector is a full vertical column
    of the model grid. In this case, one can make the increment weight depending
    on the height (or depth) of a grid point.

    Another application is to implement weakly-coupled assimilation in which
    the local state vector contains all variables, but only a subset of them is updated.

    This is achieved by givening those element that should not be updated the weight 0.

    Parameters
    ----------
    dim_l : int
        Dimension of local state vector
    weights : ndarray[np.float64, dim=1]
        Weights array. Shape: (dim_l,)
    """

def clear_increment_weights() -> None:
    r"""Deallocates the local increment weight vector in
    :func:`pyPDAF.PDAFlocal.set_increment_weights`.
    """

def set_coords_p(ndomains: int, ncoords: int, coords_p: np.ndarray) -> None:
    r"""Store the number of local analysis domains and the coordinates of the
    process-local state vector elements (or local analysis domains) in PDAF.

    The function is usually called before the analysis step, i.e. outside of
    the local analysis loop, e.g. in `py__init_dim_obs_pdaf`.

    The coordinates are used by :func:`pyPDAF.PDAFlocal.pdaf_init_dim_l_cb` to
    set the coordinates of each local analysis domain and by
    :func:`pyPDAF.PDAFomi.set_localize_iso` and its variants for the
    covariance localisation in the LEnKF and EnSRF/EAKF. The stored number of
    domains is returned by :func:`pyPDAF.PDAFlocal.pdaf_init_n_domains_cb`.

    Parameters
    ----------
    ndomains : int
        Number of local analysis domains
    ncoords : int
        Number of coordinate directions
    coords_p : ndarray[tuple[ncoords, dim_coords], np.float64]
        Array of coordinates. It must be Fortran-ordered (column-major),
        i.e. coords_p[:, i] holds the coordinates of element i.
    """

def set_n_domains(ndomains: int) -> None:
    r"""Store the number of local analysis domains.

    This can be used together with :func:`pyPDAF.PDAFlocal.pdaf_init_n_domains_cb`
    to replace a user-supplied function `py__init_n_domains_pdaf`.
    The function is usually called before the analysis step.
    :func:`pyPDAF.PDAFlocal.set_coords_p` also sets the number of domains.

    Parameters
    ----------
    ndomains : int
        Number of local analysis domains
    """

def set_domain(dim_l: int, id_l_in_p: np.ndarray, ncoords: int, coords_l: np.ndarray) -> None:
    r"""Set the properties of the current local analysis domain.

    This is called in the user-supplied function `py__init_dim_l_pdaf`.
    It extends :func:`pyPDAF.PDAFlocal.set_indices`: besides the index
    vector mapping the local state vector to the global state vector,
    it stores the dimension of the local state vector and the coordinates
    of the local analysis domain. The coordinates are then used by
    :func:`pyPDAF.PDAFomi.get_dim_obs_l_iso` and its variants.

    The indices start from 1, e.g., id_l_in_p[0] = 2 means that the first
    element of the local state vector is the 2nd element of the global
    state vector.

    Parameters
    ----------
    dim_l : int
        Dimension of local state vector
    id_l_in_p : ndarray[tuple[dim_l], np.intc]
        Indices of the local state vector elements in the PE-local global state vector
    ncoords : int
        Number of coordinate directions
    coords_l : ndarray[tuple[ncoords], np.float64]
        Coordinates of the local analysis domain
    """

def set_offset_map(dim_l: int, map: np.ndarray) -> None:
    r"""Set an index offset map for the mapping between global and local state vectors.

    The map contains index offsets that are used for all local analysis
    domains in :func:`pyPDAF.PDAFlocal.pdaf_init_dim_l_cb`: for the local domain
    `domain_p` the indices of the local state vector elements in the global
    state vector are `domain_p + map[i]`. The size of the map determines
    the local state dimension dim_l. Without a map, dim_l=1 and the
    local state vector is the element `domain_p` of the global state vector.

    The function is usually called before the analysis step.

    Parameters
    ----------
    dim_l : int
        Dimension of local state vector
    map : ndarray[tuple[dim_l], np.intc]
        Index offsets for the mapping
    """

def clear_offset_map() -> None:
    r"""Deallocate the offset map set by :func:`pyPDAF.PDAFlocal.set_offset_map`.
    """

def set_debug_domain(domain: int) -> None:
    r"""Set the index of the local analysis domain for which PDAF debug output is shown.

    This only works with :func:`pyPDAF.PDAFlocal.pdaf_init_dim_l_cb`.
    The function is usually called before the analysis step.
    Setting domain=0 deactivates the debug output.

    Parameters
    ----------
    domain : int
        Index of the local analysis domain for which to activate debug output
    """

def pdaf_init_n_domains_cb(step: int, n_domains_p: int) -> int:
    r"""Generic callback function returning the number of local analysis domains.

    It can be passed to the assimilation functions instead of a user-supplied
    function `py__init_n_domains_pdaf`. It returns the number of domains set
    by :func:`pyPDAF.PDAFlocal.set_coords_p` or
    :func:`pyPDAF.PDAFlocal.set_n_domains`.

    Parameters
    ----------
    step : int
        Current time step
    n_domains_p : int
        Process-local number of analysis domains (input value is ignored)

    Returns
    -------
    n_domains_p : int
        Process-local number of analysis domains
    """

def pdaf_init_dim_l_cb(step: int, domain_p: int, dim_l: int) -> int:
    r"""Generic callback function setting the dimension and properties of the local state vector.

    It can be passed to the assimilation functions instead of a user-supplied
    function `py__init_dim_l_pdaf`. It requires that
    :func:`pyPDAF.PDAFlocal.set_coords_p` was called before. If an offset map
    was set with :func:`pyPDAF.PDAFlocal.set_offset_map`, its size is the
    local state dimension and the indices of the local state vector are
    `domain_p + map[i]`. Otherwise dim_l=1 and the local state vector is
    the element `domain_p` of the global state vector. The function calls
    :func:`pyPDAF.PDAFlocal.set_domain` with the coordinates
    `coords_p[:, domain_p-1]`.

    Parameters
    ----------
    step : int
        Current time step
    domain_p : int
        Current local analysis domain
    dim_l : int
        Local state dimension (input value is ignored)

    Returns
    -------
    dim_l : int
        Local state dimension
    """
