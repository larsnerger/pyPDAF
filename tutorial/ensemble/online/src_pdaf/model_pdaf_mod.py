"""Module to include variables from 2D model in online coupled mode

For the online coupled mode of PDAF, this module includes variables
from the 2D tutorial model. For PDAF in its online coupling it is
the single point which directly links to the 2D-model. All other
routines import from this module. For the offline case the
variables are declared here and separately initialized.

The variables are forwarded from model_mod at the time they are
accessed (via the module-level __getattr__). Thus, they always
reflect the current values of the model, e.g.

    import model_pdaf_mod as model
    model.fieldA[:, :] = ...

__Revision history:__
* 2026-11 - Python version of the PDAF tutorial code (ensemble/online)
* Later revisions - see repository log
"""
import model_mod

# Model variables accessible through this module
_model_vars = ('nx', 'ny', 'coords_x', 'coords_y', 'total_steps',
               'fieldA', 'fieldB')


def __getattr__(name: str):
    """Forward access of model variables to model_mod"""
    if name in _model_vars:
        return getattr(model_mod, name)
    raise AttributeError(f'module {__name__!r} has no attribute {name!r}')


# *** Additional variables ***

# One might like to declare here additional variables relating
# to the model fields or model grid only used for DA.
