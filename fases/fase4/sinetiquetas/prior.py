"""Covariance on a candidate matrix, local or from the pinned AxisForge file."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import hashlib
import numpy as np

DIGEST = '075b468e050b4ea91ff9cdb104832edb0a7bc96a7a80c876c52ac2af00034dd2'


def matern52(X, length=.24, amplitude=1.):
    X = np.asarray(X, float)
    d2 = (((X[:, None]-X[None])/length)**2).sum(-1)
    z = np.sqrt(5*d2)
    return amplitude**2*(1+z+z*z/3)*np.exp(-z)


def axisforge_source(root):
    """Import axisforge_bo/models.py after checking its content. Read only."""
    p = Path(root)/'axisforge_bo/models.py'
    if hashlib.sha256(p.read_bytes().replace(b'\r\n', b'\n')).hexdigest() != DIGEST:
        raise ValueError('models.py is not the pinned revision')
    spec = spec_from_file_location('axisforge_reference_models', p)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
