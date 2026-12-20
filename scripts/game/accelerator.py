"""Optional accelerator built by build_native.py."""
import ctypes as ct
from pathlib import Path
import sys
import os

road = scenery = compose = None
if sys.platform == 'win32' and os.environ.get('STREETRACER_PYTHON') != '1':
    try:
        lib = ct.CDLL(str(Path(__file__).resolve().parents[2] / 'build/native/streetroad_v5.dll'))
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
