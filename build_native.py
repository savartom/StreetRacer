"""Build the optional Windows renderer with MinGW-w64. No global installation."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def main():
    if sys.platform != 'win32':
        raise SystemExit('Windows only. Other platforms use NumPy.')
    gcc = shutil.which('gcc')
    if not gcc:
        raise SystemExit('Add MinGW-w64 gcc to PATH or run the game with NumPy.')
    root = Path(__file__).resolve().parent
    target = root / 'build/native/streetroad_v5.dll'
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        dll = Path(tmp) / target.name
        subprocess.run([gcc, '-std=c11', '-O3', '-shared', '-static-libgcc',
                        '-Wl,--no-insert-timestamp', '-Wall', '-Wextra',
                        str(root / 'scripts/game/road.c'), '-o', str(dll)], check=True)
        # A separate process releases the file handle before replacement.
        subprocess.run([sys.executable, '-c',
                        'import ctypes, sys; lib = ctypes.CDLL(sys.argv[1]); '
                        'lib.road, lib.scenery, lib.compose', str(dll)], check=True)
        dll.replace(target)
    print(target)


if __name__ == '__main__':
    main()
