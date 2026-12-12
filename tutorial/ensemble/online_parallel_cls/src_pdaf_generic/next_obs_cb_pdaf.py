"""Initialize information for next forecast phase

User-supplied call-back routine for PDAF.

The routine is called at the initialization of the
forecasts by pyPDAF.init_forecast and then for each
subsequent forecast phase by pyPDAF.assimilate.
It has to initialize the number of time steps until
the next available observation (nsteps) and the
current model time (time). In addition the exit
flag (doexit) has to be initialized. This indicates for
the case of the flexible parallelization variant, if
the data assimilation process is completed such that
the ensemble loop in the model routine can be exited.

The routine is called by all processes

The call-back routine is the method next_obs_cb_pdaf of the
class NextObs.

Version for the 2D tutorial model.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (ensemble/online)
* Later revisions - see repository log
"""
from assim_pdaf_mod import AssimPDAF        # Assimilation variables
from parallel_pdaf_mod import Parallel      # Parallelization variables
from model_pdaf_mod import ModelGrid        # Model variables


class NextObs:
    """Provide the number of time steps until the next observation

    Attributes
    ----------
    apm : AssimPDAF
        Assimilation variables
    pe : Parallel
        Parallelization variables
    model : ModelGrid
        Model variables
    """

    def __init__(self, apm: AssimPDAF, pe: Parallel, model: ModelGrid) -> None:
        self.apm = apm
        self.pe = pe
        self.model = model

    def next_obs_cb_pdaf(self, stepnow: int, nsteps: int, doexit: int,
                         time: float) -> tuple[int, int, float]:
        """Set the number of time steps until the next observation

        Parameters
        ----------
        stepnow : int
            Number of the current time step
        nsteps : int
            Number of time steps until next obs (not initialized on input)
        doexit : int
            Whether to exit forecasting (1 for exit)
        time : float
            Current model (physical) time

        Returns
        -------
        nsteps, doexit, time
        """

        # *******************************************************
        # *** Set number of time steps until next observation ***
        # *******************************************************

        time = 0.0          # Not used in this implementation
        doexit = 0          # Not used in this implementation

        # +++ Specific part for 2D tutorial model depending on 'total_steps'

        if stepnow + self.apm.delt_obs <= self.model.total_steps:
            # *** During the assimilation process ***
            nsteps = self.apm.delt_obs   # This assumes a constant time step interval

            if self.pe.myproc_ens == 0:
                print(f'model-PDAF{stepnow:7d}   Next observation at time step{stepnow + nsteps:7d}')
        else:
            # *** End of assimilation process ***
            nsteps = 0          # No more steps

            if self.pe.myproc_ens == 0:
                print(f'model-PDAF{stepnow:7d}   No more observations - end assimilation')

        return nsteps, doexit, time
