"""PDAF-OMI observation module for type B observations

This module handles operations for one data type (called 'module-type' below):
OBSTYPE = B

__Observation type B:__
The observation type B in this tutorial are observations of fieldB
at specified model grid points.

The module provides the class ObsB. Its methods are for the particular
handling of a single observation type. They are called by the different
call-back routines of PDAF usually by the class CallbackObs in
callback_obs_pdafomi.py
Most of the methods are generic so that in practice only 2 methods
need to be adapted for a particular data type. These are the methods
for the initialization of the observation information (init_dim_obs)
and for the observation operator (obs_op).

The module and the class are named according to the observation type.
This allows to distinguish the observation type and the routines in this
module from other observation types.

In pyPDAF, the information about the observation type is stored in the
observation data type obs_f inside PDAF-OMI. It is accessed through the
index `i_obs` of this observation type, which corresponds to the variable
`thisobs` in the Fortran version. The variables of thisobs are set with
the routines pyPDAF.PDAFomi.set_*.

This method needs to be adapted for the particular observation type:
* init_dim_obs
          Count number of process-local and full observations;
          initialize vector of observations and their inverse variances;
          initialize coordinate array and index array for indices of
          observed elements of the state vector.

Optionally, one can adapt the following methods
* obs_op
          Observation operator to get full observation vector of this type.
          A change is only required if one likes to use an observation operator
          that is not provided by PDAF-OMI.
* init_dim_obs_l
          Only required if domain-localized filters (e.g. LESTKF, LETKF) are used:
          Count number of local observations of module-type according to
          their coordinates (distance from local analysis domain). Initialize
          module-internal distances and index arrays. The routine can be used
          without changes unless one, e.g., likes to use spatially varying
          localization radii.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (3dvar/offline_parallel)
* Later revisions - see repository log
"""
import numpy as np
import pyPDAF

import assim_pdaf_mod                       # Identifiers of DA methods
from assim_pdaf_mod import AssimPDAF        # Variables for assimilation
from parallel_pdaf_mod import Parallel      # Parallelization variables
from statevector_pdaf_mod import StateVector  # Statevector variables
from synobs_pdaf_mod import SynObs          # Routines for synthetic observations
from model_pdaf_mod import ModelGrid        # Model variables


class ObsB:
    """Observation type B

    Attributes
    ----------
    i_obs : int
        Index of this observation type in PDAF-OMI
        (In the Fortran version this is the variable 'thisobs')
    assim : bool
        Whether to assimilate this data type
    rms_obs : float
        Observation error standard deviation (for constant errors)
    file_obs : str
        Name stub of observation file
    stub_synobs : str
        Name stub of file for synthetic observations
    """

    def __init__(self, i_obs: int, apm: AssimPDAF, pe: Parallel,
                 sv: StateVector, grid: ModelGrid, synobs: SynObs) -> None:

        # Index of this observation type in PDAF-OMI
        self.i_obs: int = i_obs

        # Objects used by this observation type
        self.apm = apm
        self.pe = pe
        self.sv = sv
        self.grid = grid
        self.synobs = synobs

        # +++ Specific part for the observation type

        # Variables which are inputs to the class (usually set in init_pdaf)
        self.assim: bool = False                 # Whether to assimilate this data type
        self.rms_obs: float = 0.25               # Observation error standard deviation (for constant errors)
        self.file_obs: str = 'obsB'              # Name stub of observation file
        self.stub_synobs: str = 'obsB_syn_'      # Name stub of file for synthetic observations

        # One can declare further variables, e.g. for file names which can
        # be initialized in init_pdaf().

        # +++ End of specific part

        # Settings of the observation type
        self.disttype: int = 0               # Type of distance computation: 0=Cartesian
        self.ncoord: int = 2                 # Number of coordinates used for distance computation
        self.nrows: int = 1                  # Number of rows in id_obs_p
                                             # (1 for observations at grid points)

        self._firsttime: bool = True         # Flag for first call

    def init_dim_obs(self, step: int, dim_obs_out: int) -> int:
        """Initialize information on the module-type observation

        The routine is called by each filter process at the beginning of
        the analysis step before the loop through all local analysis domains.

        It has to count the number of observations of the observation type
        handled in this module according to the current time step for all
        observations required for the analyses in the loop over all local
        analysis domains on the process-local state domain.

        The following four variables have to be initialized in this routine
        * thisobs%doassim     - whether this observation is assimilated (set_doassim)
        * thisobs%disttype    - type of distance computation for localization with this observaton
        * thisobs%ncoord      - number of coordinates used for distance computation
        * thisobs%id_obs_p    - array with indices of module-type observation in process-local state vector

        Optional is the use of
        * thisobs%icoeff_p    - Interpolation coefficients for obs. operator (only if interpolation is used)
        * thisobs%domainsize  - Size of domain for periodicity for disttype=1 (<0 for no periodicity)
        * thisobs%obs_err_type - Type of observation errors for particle filter and NETF (default: 0=Gaussian)
        * thisobs%use_global obs - Whether to use global observations or restrict the observations to the relevant ones
                                 (default: 1=use global full observations)
        * thisobs%inno_omit   - Omit obs. if squared innovation larger this factor times observation variance
                                 (default: 0.0, omission is active if >0)
        * thisobs%inno_omit_ivar - Value of inverse variance to omit observation
                                 (default: 1.0e-12, change this if this value is not small compared to actual obs. error)

        Further variables are set by PDAF-OMI in the routine PDAFomi.gather_obs.

        Parameters
        ----------
        step : int
            Current time step
        dim_obs_out : int
            Dimension of full observation vector (not initialized on input)

        Returns
        -------
        dim_obs_out : int
            Dimension of full observation vector of this type
        """
        apm = self.apm
        pe = self.pe
        grid = self.grid
        i_obs = self.i_obs
        ncoord = self.ncoord
        nrows = self.nrows

        # *********************************************
        # *** Initialize full observation dimension ***
        # *********************************************

        # +++ Specific for 2D tutorial model

        if pe.myproc_assim == 0:
            print('model-PDAF     Assimilate observations - obs type B')

        # Set that this observation type is assimilated
        pyPDAF.PDAFomi.set_doassim(i_obs, 1)

        # Specify type of distance computation
        pyPDAF.PDAFomi.set_disttype(i_obs, self.disttype)   # 0=Cartesian

        # Number of coordinates used for distance computation
        pyPDAF.PDAFomi.set_ncoord(i_obs, ncoord)            # 2= compute distance over two dimensions

        # The type of observation operator is chosen by the
        # PDAF-OMI routine called in obs_op


        # ***************************************
        # *** Read process-local observations ***
        # ***************************************

        # Read observation field from file
        if pe.myproc_assim == 0:
            print(f'model-PDAF     --- read observation at step {step:6d}')

        obs_field = np.loadtxt(f'{self.file_obs}_step{step:02d}.txt')


        # ***********************************************************
        # *** Count available observations for the process domain ***
        # *** and initialize index and coordinate arrays.         ***
        # ***********************************************************

        # Observations on the process sub-domain as vector with the
        # same ordering as the process-local state vector
        obs_vec = obs_field[:, grid.offset_x_p : grid.offset_x_p + grid.nx_p].ravel(order='F')

        # *** Count valid observations that lie within the process sub-domain
        valid = obs_vec > -999.0

        # +++ End of specific part

        # Set number of local observations
        dim_obs_p = int(np.count_nonzero(valid))


        # *** Initialize vector of observations on the process sub-domain
        # *** Initialize coordinate array of observations on the process sub-domain

        if dim_obs_p > 0:

            # +++ Specific for 2D tutorial model

            # Process-local observation vector
            obs_p = obs_vec[valid]

            # Process-local coordinate array (global column index j as x, row index i as y;
            # starting from 1 as the model coordinates)
            jcoords, icoords = np.meshgrid(np.arange(grid.offset_x_p + 1,
                                                     grid.offset_x_p + grid.nx_p + 1, dtype=float),
                                           np.arange(1, grid.ny + 1, dtype=float))
            ocoord_p = np.zeros((ncoord, dim_obs_p), order='F')
            ocoord_p[0, :] = jcoords.ravel(order='F')[valid]
            ocoord_p[1, :] = icoords.ravel(order='F')[valid]

            # Process-local index array
            # This array has as many rows as required for the observation operator
            # 1 if observations are at grid points; >1 if interpolation is required
            # (The indices start from 1 as in Fortran)
            id_obs_p = np.zeros((nrows, dim_obs_p), dtype=np.intc, order='F')
            id_obs_p[0, :] = np.flatnonzero(valid) + 1 + self.sv.sfields[self.sv.id.fieldB].off


            # ****************************************************************
            # *** Define observation errors for process-local observations ***
            # ****************************************************************

            # *** Set uniform inverse observation error variances ***

            ivar_obs_p = np.full(dim_obs_p, 1.0 / (self.rms_obs*self.rms_obs))

            # +++ End of specific part

        else:

            # *** For dim_obs_p=0 allocate arrays with minimum size

            obs_p = np.zeros(1)
            ivar_obs_p = np.zeros(1)
            ocoord_p = np.zeros((ncoord, 1), order='F')
            id_obs_p = np.zeros((nrows, 1), dtype=np.intc, order='F')

        # Provide index array to PDAF-OMI
        pyPDAF.PDAFomi.set_id_obs_p(i_obs, nrows, dim_obs_p, id_obs_p)


        # *********************************************************
        # *** For twin experiment: Read synthetic observations  ***
        # *** and overwrite real observation values.            ***
        # *********************************************************

        if apm.twin_experiment and apm.filtertype != assim_pdaf_mod.PDAF_DA_GENOBS:

            # Set file name (separate files for each process)
            self.synobs.file_synobs = f'{self.stub_synobs}{pe.myproc_assim:04d}.nc'

            # Read synthetic observations
            obs_p = self.synobs.read_syn_obs(self.synobs.file_synobs, dim_obs_p, step,
                                             1 - pe.myproc_assim)


        # ****************************************
        # *** Gather global observation arrays ***
        # ****************************************

        dim_obs_out = pyPDAF.PDAFomi.gather_obs(i_obs, dim_obs_p, obs_p, ivar_obs_p,
                                                ocoord_p, ncoord, apm.cradius)


        # ****************************************************
        # *** Provide localization information to PDAF-OMI ***
        # ****************************************************

        # For covariance localization (LEnKF, EnSRF/EAKF), we use isotropic
        # localization with a spatially uniform localization radius.
        # The coordinates of the state vector elements are coords_p
        # from init_pdaf.
        if pyPDAF.PDAF.get_local_type() > 1:
            pyPDAF.PDAFomi.set_localize_covar_iso(i_obs, apm.dim_state_p, ncoord,
                                                  apm.coords_p, apm.locweight,
                                                  apm.cradius, apm.sradius)


        # ***************************************************************
        # *** When generating synthetic observations: Initialize file ***
        # ***************************************************************

        if apm.filtertype == assim_pdaf_mod.PDAF_DA_GENOBS and self._firsttime:

            # Set file name (separate files for each process)
            self.synobs.file_synobs = f'{self.stub_synobs}{pe.myproc_assim:04d}.nc'

            # Initialize file
            self.synobs.init_file_syn_obs(grid.nx_p*grid.ny, self.synobs.file_synobs, 1)

            self._firsttime = False

        return dim_obs_out

    def obs_op(self, dim_p: int, dim_obs: int, state_p: np.ndarray,
               ostate: np.ndarray) -> np.ndarray:
        """Implementation of observation operator

        This routine applies the full observation operator
        for the type of observations handled in this module.

        Here we use the observation operator for observations at
        grid points from PDAF-OMI. One can alternatively call a
        different operator routine or provide a user-coded operator.

        The routine is called by all filter processes.

        Parameters
        ----------
        dim_p : int
            Process-local state dimension
        dim_obs : int
            Dimension of full observed state (all observed fields)
        state_p : ndarray
            Process-local model state
        ostate : ndarray
            Full observed state

        Returns
        -------
        ostate : ndarray
            Full observed state
        """

        # ******************************************************
        # *** Apply observation operator H on a state vector ***
        # ******************************************************

        # Observation operator for observed grid point values
        # (The operator is only applied if the observation type is assimilated)
        return pyPDAF.PDAFomi.obs_op_gridpoint(self.i_obs, state_p, ostate)

    def obs_op_adj(self, dim_p: int, dim_obs: int, ostate: np.ndarray,
                   state_p: np.ndarray) -> np.ndarray:
        """Implementation of adjoint observation operator

        This routine applies the adjoint of the full observation
        operator for the type of observations handled in this module.

        One can choose a proper observation operator from
        PDAF-OMI or implement another observation operator here.

        The routine is called by all filter processes.

        Parameters
        ----------
        dim_p : int
            Process-local state dimension
        dim_obs : int
            Dimension of full observed state (all observed fields)
        ostate : ndarray
            Full observed state
        state_p : ndarray
            Process-local model state

        Returns
        -------
        state_p : ndarray
            Process-local model state
        """

        # ************************************************************************
        # *** Apply adjoint observation operator H^T on the observation vector ***
        # ************************************************************************

        # adjoint observation operator for observed grid point values
        return pyPDAF.PDAFomi.obs_op_adj_gridpoint(self.i_obs, ostate, state_p)

    def init_dim_obs_l(self, domain_p: int, step: int, dim_obs: int,
                       dim_obs_l: int) -> int:
        """Initialize local information on the module-type observation

        The routine is called during the loop over all local
        analysis domains. It has to initialize the information
        about local observations of the module type observation.
        It returns the number of local observations of all types
        initialized so far for the current local analysis domain
        in dim_obs_l.

        This routine calls the routine PDAFomi.init_dim_obs_l_iso
        for the observation type, which initializes further information
        about the local observations.

        The routine can usually be used without any modification.
        For the call to PDAFomi.init_dim_obs_l_iso one can specify a
        different localization radius and localization functions
        for each observation type. One can also use a spatially
        varying localization radius, such that the radius (cradius)
        would depend on the index domain_p. Only for this case,
        one needs to modify the routine.

        Parameters
        ----------
        domain_p : int
            Index of current local analysis domain (starting from 1)
        step : int
            Current time step
        dim_obs : int
            Full dimension of observation vector
        dim_obs_l : int
            Local dimension of observation vector (all types so far)

        Returns
        -------
        dim_obs_l : int
            Local dimension of observation vector including this type
        """
        apm = self.apm

        # **********************************************
        # *** Initialize local observation dimension ***
        # **********************************************

        # Coordinates of the local analysis domain
        coords_l = np.ascontiguousarray(apm.coords_p[:, domain_p - 1])

        # +++ Generic if localization cut-off radius is uniform

        return pyPDAF.PDAFomi.init_dim_obs_l_iso(self.i_obs, coords_l, apm.locweight,
                                                 apm.cradius, apm.sradius, dim_obs_l)
