"""Parse command line options for PDAF

This routine calls the command line parser to initialize
variables for the data assimilation with PDAF.

Using the parser is optional and shows one possibility
to modify the variables of the program. An alternative
to this might be a configuration file.

__Revision history:__
* 2026-12 - Class-based Python version of the PDAF tutorial code (3dvar/offline)
* Later revisions - see repository log
"""
from assim_pdaf_mod import AssimPDAF # Variables for assimilation
from io_pdaf_mod import IOPDAF       # File input/output control
from parse_pdaf import parse         # Command line parser
from init_pdaf_parse import init_pdaf_parse
from covar_pdaf_mod import Covar     # Covariance operations

# Specific for observations
from obs_A_pdafomi import ObsA       # Observation type A
from obs_B_pdafomi import ObsB       # Observation type B


def parsing_pdaf(apm: AssimPDAF, io: IOPDAF, obs_A: ObsA, obs_B: ObsB,
                 covar: Covar) -> None:
    """Parse command line options

    The attributes of the objects are modified in place.

    Parameters
    ----------
    apm : AssimPDAF
        Assimilation variables
    io : IOPDAF
        File input/output control
    obs_A : ObsA
        Observation type A
    obs_B : ObsB
        Observation type B
    covar : Covar
        Covariance operations
    """

    # *******************************************
    # *** Parse specific command line options ***
    # *******************************************

    # +++ Specific part for 2D tutorial model

    # Observation settings - particular for the implemented observation modules
    obs_A.assim = parse('assim_A', obs_A.assim)              # Whether to assimilation observation type A
    obs_B.assim = parse('assim_B', obs_B.assim)              # Whether to assimilation observation type B
    obs_A.rms_obs = parse('rms_obs_A', obs_A.rms_obs)        # Assumed uniform RMS error of the observations type A
    obs_B.rms_obs = parse('rms_obs_B', obs_B.rms_obs)        # Assumed uniform RMS error of the observations type B
    obs_A.file_obs = parse('file_obs_A', obs_A.file_obs)     # Path and name of observation file type A
    obs_B.file_obs = parse('file_obs_B', obs_B.file_obs)     # Path and name of observation file type B

    # Settings for 3D-Var
    covar.mcols_cvec_ens = parse('mcols_cvec_ens', covar.mcols_cvec_ens)  # multiplication factor for dimension of ensemble control vector

    # +++ End of specific part


    # ****************************************
    # *** Parse specific options for files ***
    # ****************************************

    io.file_covar = parse('file_covar', io.file_covar)       # Path and name of covariance matrix file
    io.path_ini = parse('path_ini', io.path_ini)             # Path to ensemble input files
    io.write_state = parse('write_state', io.write_state)    # Whether to write ensemble mean fields
    io.write_ens = parse('write_ens', io.write_ens)          # Whether to write ensemble files
    io.write_var = parse('write_var', io.write_var)          # Whether to write ensemble variance files


    # ***************************************************
    # *** Parse general command line options for PDAF ***
    # ***************************************************

    init_pdaf_parse(apm)
