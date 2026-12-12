"""Parse command line options for PDAF

This routine calls the command line parser to initialize
variables for the data assimilation with PDAF.

Using the parser is optional and shows one possibility
to modify the variables of the program. An alternative
to this might be a configuration file.

This file holds the routine for parsing the general
options that are typically used in PDAF implementations.
The case-specific options, e.g. for observations, are
handled by parsing_pdaf.py

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (ensemble/offline)
* Later revisions - see repository log
"""
from assim_pdaf_mod import AssimPDAF # Variables for assimilation
from parse_pdaf import parse         # Command line parser


def init_pdaf_parse(apm: AssimPDAF) -> None:
    """Parse general command line options for PDAF

    Parameters
    ----------
    apm : AssimPDAF
        Assimilation variables (modified in place)
    """

    # **********************************
    # *** Parse command line options ***
    # **********************************

    # Settings for ensemble initialization
    apm.type_ens_init = parse('type_ens_init', apm.type_ens_init)  # Type of ensemble initialization

    # Observation settings
    apm.delt_obs = parse('delt_obs', apm.delt_obs)                 # Time step interval between filter analyses
    apm.observe_ens = parse('observe_ens', apm.observe_ens)        # (0) apply H also to ensemble mean; (1) apply H only to ensemble states
    apm.type_obs_init = parse('type_obs_init', apm.type_obs_init)  # init obs. (0) before or (1) after call to prepostsstep
    apm.do_omi_obsstats = parse('do_omi_obsstats', apm.do_omi_obsstats)  # Whether to let PDAF-OMI compute observation statistics
    apm.twin_experiment = parse('twin_experiment', apm.twin_experiment)  # T: perform twin experiment with synthetic observations

    # Model step to process in offline mode
    apm.step_offline = parse('step', apm.step_offline)

    # Settings for model and time stepping
    apm.model_error = parse('model_error', apm.model_error)        # Control application of model error
    apm.model_err_amp = parse('model_err_amp', apm.model_err_amp)  # Amplitude of model error

    # General settings for PDAF
    apm.screen = parse('screen', apm.screen)                       # set verbosity of PDAF
    apm.dim_ens = parse('dim_ens', apm.dim_ens)                    # set ensemble size/rank of covar matrix
    apm.filtertype = parse('filtertype', apm.filtertype)           # Choose filter algorithm
    apm.subtype = parse('subtype', apm.subtype)                    # Set subtype of filter

    # Control IAU
    apm.type_iau = parse('type_iau', apm.type_iau)                 # Set whether to use incremental updating
    apm.steps_iau = parse('steps_iau', apm.steps_iau)              # Number of time steps over which IAU is applied

    # Settings for smoother
    apm.dim_lag = parse('dim_lag', apm.dim_lag)                    # Size of lag in smoother

    # Filter-specific settings
    apm.forget = parse('forget', apm.forget)                       # Set forgetting factor
    apm.type_forget = parse('type_forget', apm.type_forget)        # Set type of forgetting factor
    apm.inflate = parse('inflate', apm.inflate)                    # Set inflation/relaxation parameter for type_forget>=10
    apm.type_trans = parse('type_trans', apm.type_trans)           # Type of ensemble transformation in SEIK/ETKF/ESTKF/LSEIK/LETKF/LESTKF
    apm.type_sqrt = parse('type_sqrt', apm.type_sqrt)              # Set type of transformation square-root (SEIK-sub4, ESTKF)
    apm.rank_ana_enkf = parse('rank_ana_enkf', apm.rank_ana_enkf)  # Set rank for pseudo inverse in EnKF

    # Settings for localization in LSEIK/LETKF
    apm.cradius = parse('cradius', apm.cradius)                    # Set cut-off radius in grid points for observation domain
    apm.locweight = parse('locweight', apm.locweight)              # Set type of localizating weighting
    apm.sradius = apm.cradius                                      # By default use cradius as support radius
    apm.sradius = parse('sradius', apm.sradius)                    # Set support radius for 5th-order polynomial
                                                                   #  or radius for 1/e in exponential weighting

    # Settings for nonlinear filters
    apm.pf_res_type = parse('pf_res_type', apm.pf_res_type)        # Resampling type for particle filter
    apm.pf_noise_type = parse('pf_noise_type', apm.pf_noise_type)  # Type of perturbing noise in PF
    apm.pf_noise_amp = parse('pf_noise_amp', apm.pf_noise_amp)     # Amplitude of perturbing noise in PF
    apm.type_winf = parse('type_winf', apm.type_winf)              # Set type of weights inflation in NETF/LNETF
    apm.limit_winf = parse('limit_winf', apm.limit_winf)           # Set limit for weights inflation

    # Hybrid weights for LKNETF
    apm.type_hyb = parse('type_hyb', apm.type_hyb)                 # Set type of hybrid weight
    apm.hyb_gamma = parse('hyb_gamma', apm.hyb_gamma)              # Set hybrid filter weight for state (1.0 LETKF, 0.0 LNETF)
    apm.hyb_kappa = parse('hyb_kappa', apm.hyb_kappa)              # Set hybrid norm (>1.0)

    # Settings for 3D-Var methods
    apm.type_opt = parse('type_opt', apm.type_opt)                 # Set solver type for 3D-Var
    apm.dim_cvec = apm.dim_ens
    apm.dim_cvec = parse('dim_cvec', apm.dim_cvec)                 # Size of control vector for 3D-Var
    apm.beta_3dvar = parse('beta_3dvar', apm.beta_3dvar)           # Hybrid weight for hybrid 3D-Var
    apm.solver_iparam1 = parse('solver_iparam1', apm.solver_iparam1)  # Integer parameter 1 for solver
    apm.solver_iparam2 = parse('solver_iparam2', apm.solver_iparam2)  # Integer parameter 2 for solver
    apm.solver_rparam1 = parse('solver_rparam1', apm.solver_rparam1)  # Real parameter 1 for solver
    apm.solver_rparam2 = parse('solver_rparam2', apm.solver_rparam2)  # Real parameter 2 for solver
