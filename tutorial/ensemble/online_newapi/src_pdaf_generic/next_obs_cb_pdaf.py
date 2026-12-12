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

Version for the 2D tutorial model.

__Revision history:__
* 2026-11 - Python version of the PDAF tutorial code (ensemble/online)
* Later revisions - see repository log
"""
import assim_pdaf_mod as apm         # Assimilation variables
import parallel_pdaf_mod as ppm      # Parallelization variables
import model_pdaf_mod as model       # Model variables


def next_obs_cb_pdaf(stepnow: int, nsteps: int, doexit: int,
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

    if stepnow + apm.delt_obs <= model.total_steps:
        # *** During the assimilation process ***
        nsteps = apm.delt_obs   # This assumes a constant time step interval

        if ppm.myproc_ens == 0:
            print(f'model-PDAF{stepnow:7d}   Next observation at time step{stepnow + nsteps:7d}')
    else:
        # *** End of assimilation process ***
        nsteps = 0          # No more steps

        if ppm.myproc_ens == 0:
            print(f'model-PDAF{stepnow:7d}   No more observations - end assimilation')

    return nsteps, doexit, time
