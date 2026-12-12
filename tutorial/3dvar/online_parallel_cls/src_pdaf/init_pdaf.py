"""Interface routine to call initialization of PDAF

This routine collects the initialization of variables for PDAF.
In addition, the initialization routine calls pyPDAF.init (PDAF3_init)
to perform the internal initialization of PDAF and
pyPDAF.init_forecast is called to initialize the forecasting.

In this class-based version, init_pdaf creates the objects of the
DA system (assimilation variables, state vector, file operations,
observation types and call-back objects) and returns them collected
in an object of the class DASystem.

Since the model calls init_pdaf, assimilate_pdaf and finalize_pdaf
without arguments, the DASystem object is stored in the module
variable `das` of this module, from where assimilate_pdaf and
finalize_pdaf take it. Likewise, the parallelization variables are
taken from the module init_parallel_pdaf and the model variables
from the module model_pdaf_mod. In this way, the model code does
not need to be changed except for inserting the calls to the
PDAF interface routines.

This variant is for 3D-Var in the online mode of PDAF
with a parallelized model. It includes
the initialization calls for parameterized and ensemble/hybrid 3D-Vars.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (3dvar/online_parallel)
* Later revisions - see repository log
"""
import os
from dataclasses import dataclass

import numpy as np
import pyPDAF

from parallel_pdaf_mod import Parallel        # Parallelization variables
from assim_pdaf_mod import AssimPDAF          # Variables for assimilation
from assim_pdaf_mod import (PDAF_DA_NETF, PDAF_DA_LNETF, PDAF_DA_PF,
                            PDAF_DA_LKNETF, PDAF_DA_3DVAR)  # Identifiers of DA methods
from statevector_pdaf_mod import StateVector  # State vector variables and init routine
from io_pdaf_mod import IOPDAF                # File operations
from synobs_pdaf_mod import SynObs            # File operations for synthetic observations
from covar_pdaf_mod import Covar              # Covariance operations
from parsing_pdaf import parsing_pdaf

import init_parallel_pdaf                     # Holds the parallelization variables (pe)

# Specific for model
import model_pdaf_mod                         # Model variables (model)
from model_pdaf_mod import ModelGrid          # Type of model variables

# Specific for each observation type
from obs_A_pdafomi import ObsA                # Observation type A
from obs_B_pdafomi import ObsB                # Observation type B
from callback_obs_pdafomi import CallbackObs  # Call-back routines of PDAF-OMI

# Call-back routines
from init_ens_cb_pdaf import InitEns          # Ensemble initialization
from init_n_domains_cb_pdaf import InitNDomains  # Provide number of local analysis domains
from init_dim_l_cb_pdaf import InitDimL       # Initialize state dimension for local analysis domain
from prepost_cb_pdaf import Prepost           # User supplied pre/poststep routine
from get_obs_cb_pdaf import GetObs            # Get vector of synthetic observations from PDAF
from coll_state_cb_pdaf import CollState      # Collect a state vector from model fields
from dist_state_cb_pdaf import DistState      # Distribute a state vector to model fields
from next_obs_cb_pdaf import NextObs          # Provide time step of next observation
from init_3dvar_cb_pdaf import Init3DVar      # Initialize state for 3D-Var
from prepost_3dvar_cb_pdaf import Prepost3DVar  # User supplied pre/poststep routine for 3D-Var
from cvt_cb_pdaf import Cvt                   # Apply control vector transform matrix to control vector
from cvt_adj_cb_pdaf import CvtAdj            # Apply adjoint control vector transform matrix
from cvt_ens_cb_pdaf import CvtEns            # Transform control vector into state vector (ensemble var)
from cvt_adj_ens_cb_pdaf import CvtAdjEns     # Apply adjoint control vector transform matrix (ensemble var)

# Number of observation types handled by PDAF-OMI
N_OBSTYPES = 2


@dataclass
class DASystem:
    """Objects of the DA system

    The call-back routines for PDAF are methods of these objects.
    """
    apm: AssimPDAF                 # Variables for assimilation
    pe: Parallel                   # Parallelization variables
    model: ModelGrid               # Model variables
    sv: StateVector                # State vector
    io: IOPDAF                     # File operations
    synobs: SynObs                 # File operations for synthetic observations
    covar: Covar                   # Covariance operations for 3D-Var
    obs_A: ObsA                    # Observation type A
    obs_B: ObsB                    # Observation type B
    obs: CallbackObs               # Call-back routines of PDAF-OMI
    init_ens: InitEns              # Call-back routine for ensemble initialization
    init_n_domains: InitNDomains   # Call-back routine for number of local domains
    init_dim_l: InitDimL           # Call-back routine for local state dimension
    prepost: Prepost               # Call-back routine for pre/poststep
    get_obs: GetObs                # Call-back routine for synthetic observations
    coll_state: CollState          # Call-back routine to collect state vector
    dist_state: DistState          # Call-back routine to distribute state vector
    next_obs: NextObs              # Call-back routine for time step of next observation
    init_3dvar: Init3DVar          # Call-back routine for state initialization for 3D-Var
    prepost_3dvar: Prepost3DVar    # Call-back routine for pre/poststep for 3D-Var
    cvt: Cvt                       # Call-back routine for control vector transform
    cvt_adj: CvtAdj                # Call-back routine for adjoint control vector transform
    cvt_ens: CvtEns                # Call-back routine for ensemble control vector transform
    cvt_adj_ens: CvtAdjEns         # Call-back routine for adjoint ensemble control vector transform


# Objects of the DA system (set by init_pdaf)
das: DASystem | None = None


def init_pdaf() -> DASystem:
    """Initialize PDAF

    Returns
    -------
    das : DASystem
        Objects of the DA system (also stored in the module variable das)
    """
    global das

    # Parallelization variables (initialized by init_parallel_pdaf)
    pe = init_parallel_pdaf.pe

    # Model variables
    model = model_pdaf_mod.model

    # ***************************
    # ***   Initialize PDAF   ***
    # ***************************

    if pe.myproc_ens == 0:
        print('\nmodel-PDAF INITIALIZE PDAF - ONLINE MODE')


    # ************************************
    # ***   Create objects for the DA  ***
    # ************************************

    apm = AssimPDAF()                          # Variables for assimilation
    sv = StateVector(pe, model)                 # State vector (initialized below)
    io = IOPDAF(pe, sv, model)                 # File operations
    synobs = SynObs()                          # File operations for synthetic observations
    covar = Covar(apm, pe, io)                 # Covariance operations for 3D-Var

    # *** Observation types ***
    # (In the Fortran version each observation module declares
    #  its own variable 'thisobs'. In pyPDAF the observation types
    #  are allocated in PDAF-OMI and accessed by their index i_obs.)
    obs_A = ObsA(1, apm, pe, sv, model, synobs)
    obs_B = ObsB(2, apm, pe, sv, model, synobs)

    # *** Call-back routines ***
    das = DASystem(apm=apm, pe=pe, model=model, sv=sv, io=io, synobs=synobs, covar=covar,
                   obs_A=obs_A, obs_B=obs_B,
                   obs=CallbackObs(obs_A, obs_B),
                   init_ens=InitEns(apm, pe, io),
                   init_n_domains=InitNDomains(apm),
                   init_dim_l=InitDimL(apm),
                   prepost=Prepost(apm, pe, sv, io),
                   get_obs=GetObs(synobs),
                   coll_state=CollState(sv, model),
                   dist_state=DistState(sv, model),
                   next_obs=NextObs(apm, pe, model),
                   init_3dvar=Init3DVar(apm, pe, io),
                   prepost_3dvar=Prepost3DVar(apm, pe, sv, io, covar),
                   cvt=Cvt(apm, pe, covar),
                   cvt_adj=CvtAdj(apm, pe, covar),
                   cvt_ens=CvtEns(apm, pe, covar),
                   cvt_adj_ens=CvtAdjEns(apm, pe, covar))


    # **********************************************************
    # ***   CONTROL OF PDAF - used in call to pyPDAF.init    ***
    # **********************************************************

    # *** Ensemble settings ***
    apm.dim_ens = pe.n_modeltasks   # Size of ensemble
                                    #   We use n_modeltasks here, initialized in init_parallel_pdaf
                                    #   For parameterized 3D-Var dim_ens=1
    apm.dim_cvec = apm.dim_ens      # dimension of control vector (parameterized part)
    covar.mcols_cvec_ens = 1        # Multiplication factor for ensemble control vector (to simulate localization)

    # *** Options for DA method

    # ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
    # +++ For available options see ASSIM_PDAF_MOD and INIT_PDAF_PARSE +++
    # ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++


    # ************************************************************
    # *** Settings used in call-back routines                  ***
    # *** Here we specify value that deviate from the defaults ***
    # ************************************************************

    # *** Set DA method to 3D-Var
    apm.filtertype = PDAF_DA_3DVAR   # Type of DA method

    # *** Forecast length ***
    apm.delt_obs = 2            # Number of time steps between analysis steps

    # *** Specifications for ensemble initialization
    io.file_covar = os.path.join('..', 'generate_covar', 'covar.nc')  # Path and name of covariance matrix file
                                                                     # (generated by program generate_covar)
    io.path_ini = os.path.join('..', '..', 'inputs')  # Path to ensemble input files

    # *** Localization settings - usually set at run-time
    apm.cradius = 5.0           # Cut-off radius in local filters (in units of model coordinate)

    # +++ Specific variables for observations - see defaults in each observation class

    # *** Which observation type to assimilate
    obs_A.assim = True          # Whether to assimilation obervations of type A

    # *** Observation files
    obs_A.file_obs = os.path.join('..', '..', 'inputs', 'obsA')  # Observation file A
    obs_B.file_obs = os.path.join('..', '..', 'inputs', 'obsB')  # Observation file B

    # +++ End of specific variables for observations


    # ***********************************
    # *** Some optional functionality ***
    # ***********************************

    # *** Parse command line options - optional, but useful
    # *** One could also use a configuration file

    parsing_pdaf(apm, io, obs_A, obs_B, covar)

    # Set size of control vector for ensemble 3D-Var
    # Using mcols_cvec_ens simulates the effect when localization would be applied

    apm.dim_cvec_ens = apm.dim_ens * covar.mcols_cvec_ens

    # Initialize process-local dimensions of control vectors
    # (The control vectors are distributed for type_opt=12 and 13)

    dim_cvec_p, dim_cvec_ens_p = covar.init_cvec_decomp_pdaf(apm.dim_cvec, apm.dim_cvec_ens)


    # ***************************
    # *** Define state vector ***
    # ***************************

    apm.dim_state, apm.dim_state_p = sv.setup_statevector(apm.screen)


    # ********************************************************
    # *** Call PDAF initialization routine - all processes ***
    # ***                                                  ***
    # *** Here we include the initialization calls for     ***
    # *** parameterized and the ensemble/hybrid 3D-Vars.   ***
    # ***                                                  ***
    # *** For all filters, pyPDAF.init is first called     ***
    # *** specifying only the required parameters.         ***
    # *** Further settings are done afterwards using       ***
    # *** calls to PDAF.set_iparam & PDAF.set_rparam.      ***
    # ********************************************************

    # *** Here we specify only the required integer and real parameters
    # *** Other parameters are set using calls to PDAF.set_iparam/PDAF.set_rparam
    pdaf_param_i = np.array([apm.dim_state_p,    # State dimension
                             apm.dim_ens,        # Size of ensemble
                             apm.type_opt,       # Choose type of optimizer
                             dim_cvec_p,         # Process-local dimension of control vector (parameterized part)
                             dim_cvec_ens_p],    # Process-local dimension of control vector (ensemble part)
                            dtype=np.intc)
    pdaf_param_r = np.array([apm.forget,         # Forgetting factor
                             apm.beta_3dvar])    # Hybrid weight for hybrid 3D-Var

    if apm.subtype == 0:
        # parameterized 3D-Var
        _, _, status_pdaf = pyPDAF.init(apm.filtertype, apm.subtype, 0,
                                        pdaf_param_i, 4,
                                        pdaf_param_r, 1,
                                        das.init_3dvar.init_3dvar_cb_pdaf, apm.screen)
    else:
        # Ensemble or hybrid 3D-Var
        _, _, status_pdaf = pyPDAF.init(apm.filtertype, apm.subtype, 0,
                                        pdaf_param_i, 5,
                                        pdaf_param_r, 2,
                                        das.init_ens.init_ens_cb_pdaf, apm.screen)


    # *******************************************
    # *** Additional parameter specifications ***
    # *** -- These are all optional --        ***
    # *******************************************

    set_iparam = pyPDAF.PDAF.set_iparam
    set_rparam = pyPDAF.PDAF.set_rparam

    # Generic settings for ensemble statistical methods
    if apm.filtertype < PDAF_DA_3DVAR:
        status_pdaf = set_iparam(5, apm.type_forget, status_pdaf)      # Type of forgetting factor
        status_pdaf = set_iparam(6, apm.type_trans, status_pdaf)       # Type of ensemble transformation
        status_pdaf = set_iparam(7, apm.type_sqrt, status_pdaf)        # Type of transform square-root (SEIK-sub4/ESTKF)
        status_pdaf = set_iparam(8, apm.observe_ens, status_pdaf)      # Whether to apply observation operator to ensemble mean
        status_pdaf = set_iparam(9, apm.type_obs_init, status_pdaf)    # Initialize observation before or after call to prepoststep
        status_pdaf = set_rparam(10, apm.inflate, status_pdaf)         # Inflation or relaxation parameter for type_forget>=10

    # Optional settings for 3D-Var
    if apm.filtertype == PDAF_DA_3DVAR:
        status_pdaf = set_iparam(8, apm.observe_ens, status_pdaf)      # Whether to apply observation operator to ensemble mean
        status_pdaf = set_iparam(9, apm.type_obs_init, status_pdaf)    # Initialize observation before or after call to prepoststep
        status_pdaf = set_iparam(11, apm.type_forget, status_pdaf)     # Type of forgetting factor
        status_pdaf = set_iparam(12, apm.type_trans, status_pdaf)      # Type of ensemble transformation
        status_pdaf = set_iparam(13, apm.type_sqrt, status_pdaf)       # Type of transform square-root (SEIK-sub4/ESTKF)
        # status_pdaf = set_iparam(6, apm.solver_iparam1, status_pdaf)   # Integer solver-specific parameter 1
        # status_pdaf = set_iparam(7, apm.solver_iparam2, status_pdaf)   # Integer solver-specific parameter 2
        # status_pdaf = set_rparam(3, apm.solver_rparam1, status_pdaf)   # Real solver-specific parameter 1
        # status_pdaf = set_rparam(4, apm.solver_rparam2, status_pdaf)   # Real solver-specific parameter 2

    # Settings for NETF and LNETF
    if apm.filtertype in (PDAF_DA_NETF, PDAF_DA_LNETF):
        status_pdaf = set_iparam(4, apm.pf_noise_type, status_pdaf)  # Perturbation type
        status_pdaf = set_iparam(7, apm.type_winf, status_pdaf)      # Type of weights inflation
        status_pdaf = set_rparam(2, apm.limit_winf, status_pdaf)     # Limit for weights inflation
        status_pdaf = set_rparam(3, apm.pf_noise_amp, status_pdaf)   # Noise amplitude

    # Settings for particle filter PF
    if apm.filtertype == PDAF_DA_PF:
        status_pdaf = set_iparam(4, apm.pf_noise_type, status_pdaf)  # Perturbation type
        status_pdaf = set_iparam(6, apm.pf_res_type, status_pdaf)    # Resampling type
        status_pdaf = set_iparam(7, apm.type_winf, status_pdaf)      # Type of weights inflation
        status_pdaf = set_rparam(2, apm.limit_winf, status_pdaf)     # Limit for weights inflation
        status_pdaf = set_rparam(3, apm.pf_noise_amp, status_pdaf)   # Noise amplitude

    # Settings for hybrid filter LKNETF
    if apm.filtertype == PDAF_DA_LKNETF:
        if apm.hyb_kappa <= 0.0:
            apm.hyb_kappa = float(apm.dim_ens)                       # Recommended default
        status_pdaf = set_iparam(4, apm.type_hyb, status_pdaf)       # Choice of hybrid rule
        status_pdaf = set_rparam(2, apm.hyb_gamma, status_pdaf)      # Hybrid filter weight for state
        status_pdaf = set_rparam(3, apm.hyb_kappa, status_pdaf)      # Normalization factor for hybrid weight

    # *** Check whether initialization of PDAF was successful ***
    if status_pdaf != 0:
        print(f'\n ERROR {status_pdaf:3d} in initialization of PDAF - stopping! '
              f'(Process {pe.myproc_ens:4d})\n', flush=True)
        pyPDAF.PDAF.abort(1)

    # *** Initialize the observation types in PDAF-OMI ***
    pyPDAF.PDAFomi.init(N_OBSTYPES)


    # ***********************************************
    # *** Initialize covariance matrix for 3D-Var ***
    # ***********************************************

    covar.init_covar_pdaf()


    # ***************************************************
    # *** Settings for localization                   ***
    # ***************************************************

    # +++ Note: To define the local analysis state vectors, we
    # +++ use here a simple setup: The local state vector is a
    # +++ single element of the global state vector. This makes
    # +++ the setting of n_local_domains and local_map generic.
    # +++ One can make this more efficient by defining each local
    # +++ state vector to hold both model fields at a single
    # +++ grid point.

    # *** Set number of local analysis domains ***
    # *** (used in init_n_domains_cb_pdaf)     ***

    apm.n_local_domains = apm.dim_state_p


    # *** Set mapping vector to convert between ***
    # *** the global and local state vectors    ***
    # *** (used in init_dim_l_cb_pdaf)          ***

    apm.local_map = np.zeros(1, dtype=np.intc)


    # *** Set number of model grid dimensions  ***
    # *** used to calculate distances          ***

    # +++ Specific initialization for 2D tutorial model
    apm.n_dim = 2


    # *** Set coordinates of elements in state vector ***

    # For domain-localization we use coords_p to determine
    # the coordinates of the local analysis domains.
    # For localization in EnKF and EnSRF/EAKF, coords_p
    # is used for the computation of the distance for
    # the covariance localization.
    # coords_p is used in the observation classes in
    # init_dim_obs_l and init_dim_obs.
    # (The Fortran version provides coords_p to PDAF with
    #  PDAFlocal_set_coords_p, which is not used with pyPDAF.)

    apm.coords_p = np.zeros((apm.n_dim, apm.dim_state_p), order='F')

    # +++ Specific initialization for 2D tutorial model

    # Coordinates of the grid points with the same ordering
    # as the fields in the state vector (y-index running fastest)
    xcoords, ycoords = np.meshgrid(model.coords_x_p, model.coords_y_p)
    for sfield in sv.sfields:
        apm.coords_p[0, sfield.off : sfield.off + sfield.dim] = xcoords.ravel(order='F')
        apm.coords_p[1, sfield.off : sfield.off + sfield.dim] = ycoords.ravel(order='F')

    # +++ End of specific initialization


    # **********************
    # *** Initialize IAU ***
    # **********************

    if apm.type_iau != 0:
        status_pdaf = pyPDAF.PDAF.iau_init(apm.type_iau, apm.steps_iau)


    # *************************
    # *** Prepare forecasts ***
    # *************************

    if apm.subtype == 0:
        # parameterized 3D-Var
        status_pdaf = pyPDAF.init_forecast(das.next_obs.next_obs_cb_pdaf,
                                           das.dist_state.dist_state_cb_pdaf,
                                           das.prepost_3dvar.prepost_3dvar_cb_pdaf, status_pdaf)
    else:
        # Ensemble or hybrid 3D-Var
        status_pdaf = pyPDAF.init_forecast(das.next_obs.next_obs_cb_pdaf,
                                           das.dist_state.dist_state_cb_pdaf,
                                           das.prepost.prepost_cb_pdaf, status_pdaf)

    return das
