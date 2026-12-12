"""File reading and output for PDAF

This module provides the class IOPDAF with methods for reading the
ensemble and the covariance matrix information and for writing the
ensemble mean state, the ensemble states, and the variance fields.

The model is parallelized by a domain decomposition in the x-direction.
Each process reads its sub-domain from the files. For the output, the
global field is gathered on process 0 of COMM_assim.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (ensemble/offline_parallel)
* Later revisions - see repository log
"""
import os

import numpy as np
from mpi4py import MPI

from parallel_pdaf_mod import Parallel      # Parallelization variables
from statevector_pdaf_mod import StateVector  # State vector variables
from model_pdaf_mod import ModelGrid        # Model variables


class IOPDAF:
    """File operations for PDAF

    Attributes
    ----------
    write_state : bool
        Whether to write ensemble mean state
    write_ens : bool
        Whether to write ensemble states
    write_var : bool
        Whether to write variance state
    file_covar : str
        Path and name of covariance matrix file
    path_ini : str
        Path for input files
    pe : Parallel
        Parallelization variables
    sv : StateVector
        State vector information
    grid : ModelGrid
        Model grid variables
    """

    def __init__(self, pe: Parallel, sv: StateVector, grid: ModelGrid) -> None:
        self.pe = pe
        self.sv = sv
        self.grid = grid

        self.write_state: bool = True   # Whether to write ensemble mean state
        self.write_ens: bool = False    # Whether to write ensemble states
        self.write_var: bool = False    # Whether to write variance state

        self.file_covar: str = ''       # Path and name of covariance matrix file
        self.path_ini: str = ''         # Path for input files

    def read_ensstate_pdaf(self, member: int, state_p: np.ndarray) -> None:
        """Read state vector of an ensemble member from model output files

        Routine to read the fields into a state vector from the ensemble.
        The state vector is filled in place.

        The functionality is specific for the 2D domain of the example
        model. Each ensemble member is stored in a separate file.
        Each process initializes the part of its sub-domain.

        Parameters
        ----------
        member : int
            Ensemble member index (starting from 1)
        state_p : ndarray
            Process-local state vector
        """

        grid = self.grid

        # *** Read fields

        for sfield in self.sv.sfields:
            filename = os.path.join(self.path_ini, f'ens{sfield.fname}_{member:02d}.txt')

            field = np.loadtxt(filename)
            state_p[sfield.off : sfield.off + sfield.dim] = \
                field[:, grid.offset_x_p : grid.offset_x_p + grid.nx_p].ravel(order='F')

    def read_state_pdaf(self, state_p: np.ndarray) -> None:
        """Read fields into state vector from a model output file

        The state vector is filled in place.

        The functionality is specific for the 2D domain of the example
        model.

        Parameters
        ----------
        state_p : ndarray
            Process-local state vector
        """

        grid = self.grid

        # *** Read fields

        for sfield in self.sv.sfields:
            filename = os.path.join(self.path_ini, f'state{sfield.fname}_ini.txt')

            field = np.loadtxt(filename)
            state_p[sfield.off : sfield.off + sfield.dim] = \
                field[:, grid.offset_x_p : grid.offset_x_p + grid.nx_p].ravel(order='F')

    def write_pdaf(self, step: int, dim_p: int, dim_ens: int, state_p: np.ndarray,
                   ens_p: np.ndarray, variance_p: np.ndarray) -> None:
        """Write fields from state vector

        Routine collecting the writing of the ensemble mean state,
        the ensemble states, and the variance fields. This routine
        sets the file name and then calls the actual output routine.

        The functionality is specific for the 2D domain of the example
        model by assuming that each field is stored in a separate file.

        Parameters
        ----------
        step : int
            Current time step (negative for call after forecast)
        dim_p : int
            Process-local state dimension
        dim_ens : int
            Size of state ensemble
        state_p : ndarray
            Process-local forecast/analysis state
        ens_p : ndarray
            Process-local state ensemble
        variance_p : ndarray
            Process-local variance vector
        """

        # **********************
        # *** INITIALIZATION ***
        # **********************

        if step == 0:
            anastr = 'ini'
        elif step < 0:
            anastr = 'for'
        else:
            anastr = 'ana'

        # Set string for time step
        stepstr = f'{abs(step):02d}'


        # *******************
        # *** File output ***
        # *******************

        # *** Write ensemble mean state fields ***

        if self.write_state:
            for sfield in self.sv.sfields:
                # Set file name
                filename = f'state{sfield.fname}_step{stepstr}_{anastr}.txt'

                # Call generic writing routine
                self.write_field_pdaf(step, filename,
                                      state_p[sfield.off : sfield.off + sfield.dim])

        # *** Write ensemble state fields ***

        if self.write_ens:
            for member in range(1, dim_ens + 1):
                for sfield in self.sv.sfields:
                    # Set file name
                    filename = f'ens{sfield.fname}_{member:02d}_step{stepstr}_{anastr}.txt'

                    # Call generic writing routine
                    self.write_field_pdaf(step, filename,
                                          ens_p[sfield.off : sfield.off + sfield.dim, member - 1])

        # *** Write ensemble variance fields ***

        if self.write_var:
            for sfield in self.sv.sfields:
                # Set file name
                filename = f'variance{sfield.fname}_step{stepstr}_{anastr}.txt'

                # Call generic writing routine
                self.write_field_pdaf(step, filename,
                                      variance_p[sfield.off : sfield.off + sfield.dim])

    def write_field_pdaf(self, step: int, filename: str, fieldvec_p: np.ndarray) -> None:
        """Write a single field

        This routine writes a field from the 2D tutorial model.
        It gets the process-local part of the field in form of a vector,
        e.g. a part of a state vector. The global field is gathered
        on process 0 of COMM_assim, which writes it into a 2D array
        assuming the ordering used in the state vector (y-index running
        fastest).

        Parameters
        ----------
        step : int
            Current time step (negative for call after forecast)
        filename : str
            Name of output file
        fieldvec_p : ndarray
            Vector holding the process-local part of a single model field
        """
        grid = self.grid
        comm_assim = MPI.Comm.f2py(self.pe.COMM_assim)

        # **************************************
        # *** Use MPI to obtain global field ***
        # **************************************

        # Since the sub-domains are blocks of columns and the y-index
        # runs fastest in the state vector, the gathered vector is the
        # global field in the same ordering.
        if self.pe.myproc_assim == 0:
            fieldvec = np.zeros(grid.ny * grid.nx)
        else:
            fieldvec = None

        # Gather global field
        comm_assim.Gather(np.ascontiguousarray(fieldvec_p), fieldvec, root=0)


        # *******************
        # *** File output ***
        # *******************

        if self.pe.myproc_assim == 0:
            field = fieldvec.reshape((grid.ny, grid.nx), order='F')
            np.savetxt(filename, field)

    def read_covar_pdaf(self, dim_ens: int,
                        state_p: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Read covariance matrix information

        Routine to read the sub-domain part of the EOFs from a
        covariance matrix file and the related singular values. The mean state is
        stored in state_p.

        The functionality is specific for the 2D domain of the example
        model since the covariance matrix file contains the fields
        as 2D arrays. The file is a netCDF file, so that the
        Python package netCDF4 is required.

        Parameters
        ----------
        dim_ens : int
            Ensemble size
        state_p : ndarray
            Process-local mean state (filled in place)

        Returns
        -------
        eofs_p : ndarray
            Process-local EOFs, shape (dim_p, dim_ens-1)
        svals : ndarray
            Singular values
        """
        import netCDF4

        if self.pe.myproc_assim == 0:
            print(f'model-PDAF     --- read covariance information from {self.file_covar}')

        eofs_p = np.zeros((len(state_p), dim_ens - 1), order='F')

        with netCDF4.Dataset(self.file_covar, 'r') as ncfile:

            # Read rank stored in file
            rank_file = len(ncfile.dimensions['rank'])

            # Check consistency of dimensions
            if rank_file < dim_ens - 1:
                # *** Rank stored in file is smaller than requested EOF rank ***
                print('Rank stored in file is smaller than requested EOF rank', flush=True)
                import pyPDAF
                pyPDAF.PDAF.abort(1)

            # *** Read singular values
            svals = np.array(ncfile['sigma'][:dim_ens - 1], dtype=float)

            # +++ Note on ordering:
            # +++ In the netCDF file a field has the dimensions (nx, ny)
            # +++ (in C order, with ny running fastest). Thus ravel() provides
            # +++ the same ordering as in the state vector.

            # +++ For the sub-domain we read the slice
            # +++ offset_x_p : offset_x_p+nx_p in x-direction.

            ix0 = self.grid.offset_x_p
            ix1 = ix0 + self.grid.nx_p

            for sfield in self.sv.sfields:
                # Read mean state
                state_p[sfield.off : sfield.off + sfield.dim] = \
                    np.asarray(ncfile['mean' + sfield.fname][ix0:ix1, :]).ravel()

                # Read eofs
                for j in range(dim_ens - 1):
                    eofs_p[sfield.off : sfield.off + sfield.dim, j] = \
                        np.asarray(ncfile['u_svd' + sfield.fname][j, ix0:ix1, :]).ravel()

        return eofs_p, svals

    def read_mean_covar_pdaf(self, state_p: np.ndarray) -> None:
        """Read mean state from covariance matrix file

        Routine to read the mean state variable from the
        file holding the covariance matrix. The state vector
        is filled in place.

        The file is a netCDF file, so that the Python package
        netCDF4 is required.

        Parameters
        ----------
        state_p : ndarray
            Process-local mean state
        """
        import netCDF4

        # Range of the sub-domain in x-direction
        ix0 = self.grid.offset_x_p
        ix1 = ix0 + self.grid.nx_p

        with netCDF4.Dataset(self.file_covar, 'r') as ncfile:

            # Read mean state
            for sfield in self.sv.sfields:
                state_p[sfield.off : sfield.off + sfield.dim] = \
                    np.asarray(ncfile['mean' + sfield.fname][ix0:ix1, :]).ravel()
