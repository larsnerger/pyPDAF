"""Get vector of synthetic observations from PDAF

User-supplied call-back routine for PDAF.

The routine is called when synthetic observations are generated with
PDAF. With the call, the user is provided with a generated observation
vector. This can then e.g. be written to a file using write_syn_obs.

The routine is called by all filter processes.

The call-back routine is the method get_obs_cb_pdaf of the
class GetObs.

The routine is generic, but has to be part of the user code
because it is a call-back routine for PDAF.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (ensemble/offline)
* Later revisions - see repository log
"""
import numpy as np

from synobs_pdaf_mod import SynObs   # File operations for synthetic observations


class GetObs:
    """Store generated synthetic observations

    Attributes
    ----------
    synobs : SynObs
        File operations for synthetic observations
    """

    def __init__(self, synobs: SynObs) -> None:
        self.synobs = synobs

    def get_obs_cb_pdaf(self, step: int, dim_obs: int,
                        observation: np.ndarray) -> np.ndarray:
        """Store a vector of synthetic observations

        Parameters
        ----------
        step : int
            Current time step
        dim_obs : int
            Dimension of obs. vector
        observation : ndarray
            Observation vector

        Returns
        -------
        observation : ndarray
            Observation vector (unchanged)
        """

        # *************************
        # *** store observation ***
        # *************************

        # Note 'file_synobs' is set in the observation class when
        # initializing the output file

        self.synobs.write_syn_obs(step, self.synobs.file_synobs,
                                  dim_obs, observation, 1)

        return observation
