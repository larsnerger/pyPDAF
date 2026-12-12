"""callback_obs_pdafomi

This file provides the class CallbackObs with interface routines between
the call-back routines of PDAF and the observation-specific routines in
PDAF-OMI. This structure collects all calls to observation-specific
routines in this single file to make it easier to find the routines that
need to be adapted.

The routines here are mainly pure pass-through routines. Thus they
simply call one of the routines from PDAF-OMI. Partly some additional
variable is required, e.g. to specify the offset of an observation
in the observation vector containing all observation types. These
cases are described in the routines.

**Adding an observation type:**
  When adding an observation type, one has to add one module
  obs_OBSTYPE_pdafomi (e.g. based on obs_A_pdafomi.py), create the
  observation object in init_pdaf.py, and increase N_OBSTYPES there.
  In addition one has to add the object to CallbackObs and a call to
  the different methods included in this file. It is recommended to
  keep the order of the calls consistent over all files.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (3dvar/offline)
* Later revisions - see repository log
"""
import numpy as np

# Include classes for different observations
from obs_A_pdafomi import ObsA
from obs_B_pdafomi import ObsB


class CallbackObs:
    """Call-back routines of PDAF-OMI

    Attributes
    ----------
    obs_A : ObsA
        Observation type A
    obs_B : ObsB
        Observation type B
    """

    def __init__(self, obs_A: ObsA, obs_B: ObsB) -> None:
        self.obs_A = obs_A
        self.obs_B = obs_B

    def init_dim_obs_pdafomi(self, step: int, dim_obs: int) -> int:
        """Call-back routine for init_dim_obs

        This routine calls the observation-specific
        methods init_dim_obs.

        Parameters
        ----------
        step : int
            Current time step
        dim_obs : int
            Dimension of full observation vector (not initialized on input)

        Returns
        -------
        dim_obs : int
            Dimension of full observation vector
        """

        # *********************************************
        # *** Initialize full observation dimension ***
        # *********************************************

        # Initialize number of observations
        dim_obs = 0

        # Call observation-specific routines
        # The routines are independent, so it is not relevant
        # in which order they are called

        if self.obs_A.assim:
            dim_obs_type = self.obs_A.init_dim_obs(step, 0)
            dim_obs = dim_obs + dim_obs_type
        if self.obs_B.assim:
            dim_obs_type = self.obs_B.init_dim_obs(step, 0)
            dim_obs = dim_obs + dim_obs_type

        return dim_obs

    def obs_op_pdafomi(self, step: int, dim_p: int, dim_obs: int,
                       state_p: np.ndarray, ostate: np.ndarray) -> np.ndarray:
        """Call-back routine for obs_op

        This routine calls the observation-specific
        methods obs_op.

        Parameters
        ----------
        step : int
            Current time step
        dim_p : int
            Process-local state dimension
        dim_obs : int
            Dimension of full observed state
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

        # The order of these calls is not relevant as the setup
        # of the overall observation vector is defined by the
        # order of the calls in init_dim_obs_pdafomi

        ostate = self.obs_A.obs_op(dim_p, dim_obs, state_p, ostate)
        ostate = self.obs_B.obs_op(dim_p, dim_obs, state_p, ostate)

        return ostate

    def init_dim_obs_l_pdafomi(self, domain_p: int, step: int, dim_obs: int,
                               dim_obs_l: int) -> int:
        """Call-back routine for init_dim_obs_l

        This routine calls the observation-specific
        methods init_dim_obs_l.

        Parameters
        ----------
        domain_p : int
            Index of current local analysis domain
        step : int
            Current time step
        dim_obs : int
            Full dimension of observation vector
        dim_obs_l : int
            Local dimension of observation vector (not initialized on input)

        Returns
        -------
        dim_obs_l : int
            Local dimension of observation vector
        """

        # **********************************************
        # *** Initialize local observation dimension ***
        # **********************************************

        # Call init_dim_obs_l specific for each observation.
        # Each call adds the number of local observations of its
        # type to dim_obs_l.

        dim_obs_l = 0
        dim_obs_l = self.obs_A.init_dim_obs_l(domain_p, step, dim_obs, dim_obs_l)
        dim_obs_l = self.obs_B.init_dim_obs_l(domain_p, step, dim_obs, dim_obs_l)

        return dim_obs_l

    def obs_op_lin_pdafomi(self, step: int, dim_p: int, dim_obs: int,
                           state_p: np.ndarray, ostate: np.ndarray) -> np.ndarray:
        """Call-back routine for obs_op_lin

        This routine calls the observation-specific methods
        obs_op. For the linear observation operators of this
        tutorial, the linearized operator is the operator itself.

        Parameters
        ----------
        step : int
            Current time step
        dim_p : int
            Process-local state dimension
        dim_obs : int
            Dimension of full observed state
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

        # The order of these calls is not relevant as the setup
        # of the overall observation vector is defined by the
        # order of the calls in init_dim_obs_pdafomi

        ostate = self.obs_A.obs_op(dim_p, dim_obs, state_p, ostate)
        ostate = self.obs_B.obs_op(dim_p, dim_obs, state_p, ostate)

        return ostate

    def obs_op_adj_pdafomi(self, step: int, dim_p: int, dim_obs: int,
                           ostate: np.ndarray, state_p: np.ndarray) -> np.ndarray:
        """Call-back routine for obs_op_adj

        This routine calls the observation-specific
        methods obs_op_adj.

        Parameters
        ----------
        step : int
            Current time step
        dim_p : int
            Process-local state dimension
        dim_obs : int
            Dimension of full observed state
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

        # The order of these calls is not relevant as the setup
        # of the overall observation vector is defined by the
        # order of the calls in init_dim_obs_pdafomi

        state_p = self.obs_A.obs_op_adj(dim_p, dim_obs, ostate, state_p)
        state_p = self.obs_B.obs_op_adj(dim_p, dim_obs, ostate, state_p)

        return state_p
