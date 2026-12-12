"""Module for assimilation variables

This module provides the class AssimPDAF, which holds the variables
needed by the user code for the assimilation. For simplicity, all
assimilation-related variables are stored in this class, even if they
are only used for the filter initialization. The class declares the
variables and sets defaults.

When using init_pdaf_parse, most variables can be
specified as a command line argument.

The module is generic.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (ensemble/offline)
* Later revisions - see repository log
"""
from dataclasses import dataclass, field

import numpy as np

# Identifiers of DA methods (as PDAF_DA_* in the Fortran module PDAF)
PDAF_DA_SEIK = 1
PDAF_DA_ENKF = 2
PDAF_DA_LSEIK = 3
PDAF_DA_ETKF = 4
PDAF_DA_LETKF = 5
PDAF_DA_ESTKF = 6
PDAF_DA_LESTKF = 7
PDAF_DA_LENKF = 8
PDAF_DA_NETF = 9
PDAF_DA_LNETF = 10
PDAF_DA_LKNETF = 11
PDAF_DA_PF = 12
PDAF_DA_ENSRF = 13
PDAF_DA_GENOBS = 100
PDAF_DA_3DVAR = 200


@dataclass
class AssimPDAF:
    """Variables for the assimilation

    An instance of this class is created in init_pdaf and passed
    to all objects that need access to the assimilation settings.
    """
    # Settings for ensemble initialization
    type_ens_init: int = 1         # Type of ensemble init:
                                   # (1) read model files; use mean state from these files
                                   # (2) read model files & central state from model files
                                   # (3) read model files; use mean state from covariance file
                                   # (4) generate ensemble from covariance matrix

    # Settings for state vector size
    dim_state: int = 0             # Global model state dimension
    dim_state_p: int = 0           # Model state dimension for process-local domain
    n_dim: int = 0                 # Number of model dimensions

    # Settings for time stepping - available as command line options
    model_error: bool = False      # Control application of model error
    model_err_amp: float = 0.0     # Amplitude for model error
    step_offline: int = 0          # Model step to process in offline mode

    # Settings for observations - available as command line options
    delt_obs: int = 1              # time step interval between assimilation steps
    observe_ens: int = 0           # (0) apply H also to ensemble mean; (1) apply H only to ensemble states
    type_obs_init: int = 0         # init obs. (0) before or (1) after call to prepostsstep
    twin_experiment: bool = False  # Whether to run an twin experiment with synthetic observations
    do_omi_obsstats: bool = True   # Whether to let OMI compute observation statistics

    # General control of PDAF - available as command line options
    screen: int = 2                # Control verbosity of PDAF
                                   # * (0) no outputs
                                   # * (1) progress info
                                   # * (2) add timings
                                   # * (3) debugging output
    dim_ens: int = 0               # Size of ensemble
    filtertype: int = 6            # Select filter algorithm:
                                   #   * SEIK (1), EnKF (2), LSEIK (3), ETKF (4)
                                   #   LETKF (5), ESTKF (6), LESTKF (7), NETF (9), LNETF (10)
                                   #   LKNETF (11), PF (12), EnSRF/EAKF (13)
                                   # GENOBS (100), 3DVAR (200)
    subtype: int = 0               # Subtype of filter algorithm
                                   #   * SEIK:
                                   #     (0) ensemble forecast; new formulation
                                   #     (1) ensemble forecast; old formulation
                                   #     (2) SEIK with ensemble transformation
                                   #     (10) fixed error space basis
                                   #     (11) fixed state covariance matrix
                                   #   * LSEIK:
                                   #     (0) ensemble forecast;
                                   #     (2) LSEIK with ensemble transformation
                                   #     (10) fixed error space basis
                                   #     (11) fixed state covariance matrix
                                   #   * ETKF:
                                   #     (0) ETKF using T-matrix like SEIK
                                   #     (1) ETKF following Hunt et al. (2007)
                                   #       There are no fixed basis/covariance cases, as
                                   #       these are equivalent to SEIK subtypes 2/3
                                   #   * LETKF:
                                   #     (0) LETKF using T-matrix like SEIK
                                   #     (1) LETKF following Hunt et al. (2007)
                                   #       There are no fixed basis/covariance cases, as
                                   #       these are equivalent to LSEIK subtypes 2/3
                                   #   * EnKF:
                                   #     (0) analysis for large observation dimension
                                   #     (1) analysis for small observation dimension
                                   #   * LEnKF:
                                   #     (0) standard analysis
                                   #   * ESTKF:
                                   #     (0) standard ESTKF
                                   #       There are no fixed basis/covariance cases, as
                                   #       these are equivalent to SEIK subtypes 2/3
                                   #   * LESTKF:
                                   #     (0) standard LESTKF
                                   #       There are no fixed basis/covariance cases, as
                                   #       these are equivalent to LSEIK subtypes 2/3
                                   #   * NETF:
                                   #     (0) standard NETF
                                   #   * LNETF:
                                   #     (0) standard LNETF
                                   #   * LKNETF:
                                   #     (0) HNK: 2-step LKNETF with NETF before LETKF
                                   #     (1) HKN: 2-step LKNETF with LETKF before NETF
                                   #     (2) HSync: LKNETF synchronous
                                   #   * PF:
                                   #     (0) standard PF
                                   #   * ENSRF/EAKF:
                                   #     (0) ENSRF with serial observation processing
                                   #     (1) EAKF with local least square regression
                                   #   * 3D-Var:
                                   #     (0) parameterized 3D-Var
                                   #     (1) 3D Ensemble Var using LESTKF for ensemble update
                                   #     (2) 3D Ensemble Var using ESTKF for ensemble update
                                   #     (3) hybrid 3D-Var using LESTKF for ensemble update
                                   #     (4) hybrid 3D-Var using ESTKF for ensemble update
    type_iau: int = 0              # Type of incremental updating:
                                   #     (0) no IAU
                                   #     (1) constant IAU weight
                                   #     (2) linear increase/decrease with maimum in middle of period
                                   #     (3) Null IAU: initialize increments arrays, but do not add increment
    steps_iau: int = 1             # Number of time steps over which IAU is applied
    dim_lag: int = 0               # Number of time instances for smoother

    # Filter settings - available as command line options
    #    ! General
    type_forget: int = 0           # Type of forgetting factor or inflation method
                                   #  SEIK/LSEIK/ETKF/LETKF/ESTKF/LESTKF
                                   #   (0) fixed
                                   #   (1) global adaptive
                                   #   (2) local adaptive for LSEIK/LETKF/LESTKF
                                   #  NETF/LNETF/PF
                                   #   (0) apply inflation on forecast ensemble
                                   #   (2) apply inflation on analysis ensemble
                                   #  All DA methods (needs specification of 'inflate')
                                   #   (10) inflate forecast ensemble
                                   #   (11) inflate analysis ensemble
                                   #   (20) RTPS (relaxation to prior spread)
                                   #   (30) RTPP (relaxation to prior perturbations)
    forget: float = 1.0            # Forgetting factor for inflation at filter analysis
    inflate: float = 1.0           # Inflation or relaxation parameter (for type_forget>=10)
    dim_bias: int = 0              # dimension of bias vector
    #    ! All localized filters
    n_local_domains: int = 1       # Number of local analysis domains
    cradius: float = 0.0           # Cut-off radius for local observation domain
    locweight: int = 2             # * Type of localizing weighting of observations
                                   #   (0) constant weight of 1
                                   #   (1) exponentially decreasing with SRADIUS
                                   #   (2) use 5th-order polynomial
                                   #   (3) regulated localization of R with mean error variance
                                   #   (4) regulated localization of R with single-point error variance
    sradius: float = 0.0           # Support radius for 5th order polynomial
                                   #   or radius for 1/e for exponential weighting
    #    ! ENKF
    rank_ana_enkf: int = 0         # Rank to be considered for inversion of HPH in analysis of EnKF
                                   #  (0) for analysis w/o eigendecomposition
    #    ! SEIK/ETKF/ESTKF/LSEIK/LETKF/LESTKF/NETF/LNETF/LKNETF
    type_trans: int = 0            # Type of ensemble transformation
                                   # * SEIK/LSEIK:
                                   # (0) use deterministic omega
                                   # (1) use random orthonormal omega orthogonal to (1,...,1)^T
                                   # (2) use product of (0) with random orthonormal matrix with
                                   #     eigenvector (1,...,1)^T
                                   # * ETKF/LETKF with subtype=4:
                                   # (0) use deterministic symmetric transformation
                                   # (2) use product of (0) with random orthonormal matrix with
                                   #     eigenvector (1,...,1)^T
                                   # * ESTKF/LESTKF:
                                   # (0) use deterministic omega
                                   # (1) use random orthonormal omega orthogonal to (1,...,1)^T
                                   # (2) use product of (0) with random orthonormal matrix with
                                   #     eigenvector (1,...,1)^T
                                   # * NETF/LNETF:
                                   # (0) use random orthonormal transformation orthogonal to (1,...,1)^T
                                   # (1) use identity transformation
                                   # * LKNETF:
                                   # (0) use random orthonormal transformation orthogonal to (1,...,1)^T
                                   # (1) use identity transformation
    #    ! SEIK-subtype4/LSEIK-subtype4/ESTKF/LESTKF
    type_sqrt: int = 0             # * Type of the transform matrix square-root
                                   #   (0) symmetric square root
                                   #   (1) Cholesky decomposition
    #    ! NETF/LNETF/PF
    type_winf: int = 0             # Set weights inflation:
                                   #   (0) no weights inflation
                                   #   (1) use N_eff/N>limit_winf
    limit_winf: float = 0.5        # Limit for weights inflation: N_eff/N>limit_winf
    #    ! hybrid LKNETF
    type_hyb: int = 3              # * Type of hybrid weight:
                                   #   (0) use fixed hybrid weight hyb_gamma
                                   #   (1) use gamma_lin: (1 - N_eff/N_e)*hyb_gamma
                                   #   (2) use gamma_alpha: hybrid weight from N_eff/N>=hyb_gamma
                                   #   (3) use gamma_ska: 1 - min(s,k)/sqrt(hyb_kappa) with N_eff/N>=hyb_gamma
                                   #   (4) use gamma_sklin: 1 - min(s,k)/sqrt(hyb_kappa) >= 1-N_eff/N>=hyb_gamma
    hyb_gamma: float = 0.8         # Hybrid filter weight for state (1.0: LETKF, 0.0 LNETF)
    hyb_kappa: float = 0.0         # Hybrid norm for using skewness and kurtosis
                                   #   (<=0.0: use recommended default dim_ens)
    #    ! Particle filter
    pf_res_type: int = 1           # * Resampling type for PF
                                   #   (1) probabilistic resampling
                                   #   (2) stochastic universal resampling
                                   #   (3) residual resampling
    pf_noise_type: int = 0         # * Resampling type for PF
                                   #   (0) no perturbations, (1) constant stddev,
                                   #   (2) amplitude of stddev relative of ensemble variance
    pf_noise_amp: float = 0.0      # Noise amplitude (>=0.0, only used if pf_noise_type>0)

    #    ! 3D-Var
    type_opt: int = 1              # * Type of minimizer for 3DVar
                                   #   (1) LBFGS (default)
                                   #   (2) CG+
                                   #   (3) plain CG
                                   #   (12) CG+ parallelized
                                   #   (13) plain CG parallelized
    dim_cvec: int = 0              # Size of control vector (parameterized part; for subtypes 0,1)
    dim_cvec_ens: int = 0          # Size of control vector (ensemble part; for subtypes 1,2)
    beta_3dvar: float = 0.5        # Hybrid weight for hybrid 3D-Var
    solver_iparam1: int = 2        # Solver specific parameter
                                   #  LBFGS: parameter m (default=5)
                                   #       Number of corrections used in limited memory matrix; 3<=m<=20
                                   #  CG+: parameter method (default=2)
                                   #       (1) Fletcher-Reeves, (2) Polak-Ribiere, (3) positive Polak-Ribiere
                                   #  CG: maximum number of iterations (default=200)
    solver_iparam2: int = 1        # Solver specific parameter
                                   #  LBFGS: - not used -
                                   #  CG+: parameter irest (default=1)
                                   #       (0) no restarts; (n>0) restart every n steps
                                   #  CG: - not used -
    solver_rparam1: float = 1.0e-5 # Solver specific parameter
                                   #  LBFGS: limit for stopping iterations 'pgtol' (default=1.0e-5)
                                   #  CG+: convergence parameter 'eps' (default=1.0e-5)
                                   #  CG: conpergence parameter 'eps' (default=1.0e-6)
    solver_rparam2: float = 1.0e+7 # Solver specific parameter
                                   #  LBFGS: tolerance in termination test 'factr' (default=1.0e+7)
                                   #  CG+: - not used -
                                   #  CG: - not used -

    #    ! Other variables - _NOT_ available as command line options!
    time: float = 0.0              # model time
    coords_p: np.ndarray = field(  # Coordinates of process-local state vector
        default_factory=lambda: np.zeros((0, 0), order='F'))  # entries, shape (n_dim, dim_state_p)
    local_map: np.ndarray = field( # Mapping array for local state vector
        default_factory=lambda: np.zeros(0, dtype=np.intc))
