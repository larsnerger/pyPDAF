"""Parse command line options for PDAF

This routine calls the command line parser to initialize
variables for the data assimilation with PDAF.

Using the parser is optional and shows one possibility
to modify the variables of the program. An alternative
to this might be a configuration file.

__Revision history:__
* 2026-11 - Python version of the PDAF tutorial code (ensemble/online)
* Later revisions - see repository log
"""
import io_pdaf_mod                   # File input/output control
from parse_pdaf import parse         # Command line parser
from init_pdaf_parse import init_pdaf_parse

# Specific for observations
import obs_A_pdafomi                 # Variables for observation type A
import obs_B_pdafomi                 # Variables for observation type B


def parsing_pdaf() -> None:
    """Parse command line options"""

    # *******************************************
    # *** Parse specific command line options ***
    # *******************************************

    # +++ Specific part for 2D tutorial model

    # Observation settings - particular for the implemented observation modules
    obs_A_pdafomi.assim_A = parse('assim_A', obs_A_pdafomi.assim_A)          # Whether to assimilation observation type A
    obs_B_pdafomi.assim_B = parse('assim_B', obs_B_pdafomi.assim_B)          # Whether to assimilation observation type B
    obs_A_pdafomi.rms_obs_A = parse('rms_obs_A', obs_A_pdafomi.rms_obs_A)    # Assumed uniform RMS error of the observations type A
    obs_B_pdafomi.rms_obs_B = parse('rms_obs_B', obs_B_pdafomi.rms_obs_B)    # Assumed uniform RMS error of the observations type B
    obs_A_pdafomi.file_obs_A = parse('file_obs_A', obs_A_pdafomi.file_obs_A) # Path and name of observation file type A
    obs_B_pdafomi.file_obs_B = parse('file_obs_B', obs_B_pdafomi.file_obs_B) # Path and name of observation file type B

    # +++ End of specific part


    # ****************************************
    # *** Parse specific options for files ***
    # ****************************************

    io_pdaf_mod.file_covar = parse('file_covar', io_pdaf_mod.file_covar)    # Path and name of covariance matrix file
    io_pdaf_mod.path_ini = parse('path_ini', io_pdaf_mod.path_ini)          # Path to ensemble input files
    io_pdaf_mod.write_state = parse('write_state', io_pdaf_mod.write_state) # Whether to write ensemble mean fields
    io_pdaf_mod.write_ens = parse('write_ens', io_pdaf_mod.write_ens)       # Whether to write ensemble files
    io_pdaf_mod.write_var = parse('write_var', io_pdaf_mod.write_var)       # Whether to write ensemble variance files


    # ***************************************************
    # *** Parse general command line options for PDAF ***
    # ***************************************************

    init_pdaf_parse()
