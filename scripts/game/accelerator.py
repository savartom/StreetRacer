"""Optional accelerator installed into the project virtual environment."""
import ctypes as ct
from pathlib import Path
import sys

road = scenery = compose = None
if sys.platform == 'win32' and sys.prefix != sys.base_prefix:
    try:
        lib = ct.CDLL(str(Path(sys.prefix) / 'streetroad_v4.dll'))
        compose = lib.compose
        compose.argtypes = [ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_void_p]+[ct.c_int]*6
        compose.restype = None
        road = lib.road
        scenery = lib.scenery
        scenery.argtypes = [ct.c_void_p,ct.c_int,ct.c_int,ct.c_void_p]+[ct.c_int]*6
        scenery.restype = None
        road.argtypes = [ct.c_void_p,ct.c_int,ct.c_int,ct.c_void_p]+[ct.c_double]*6+[ct.c_int,ct.c_void_p]
        road.restype = None
    except (OSError, AttributeError):
        road = scenery = compose = None
