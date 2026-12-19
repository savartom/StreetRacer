"""Optional accelerator installed into the project virtual environment."""
import ctypes as ct
from pathlib import Path
import sys

road = None
if sys.platform == 'win32' and sys.prefix != sys.base_prefix:
    try:
        road = ct.CDLL(str(Path(sys.prefix) / 'streetroad_v2.dll')).road
        road.argtypes = [ct.c_void_p,ct.c_int,ct.c_int,ct.c_void_p]+[ct.c_double]*6+[ct.c_int]
        road.restype = None
    except (OSError, AttributeError):
        road = None
