"""Package an existing PyInstaller onedir build with tracked game assets."""
import hashlib
import shutil
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parent
out = Path(sys.argv[1]).resolve()
game = out / 'dist/StreetRacer'
lic = game / 'licenses'
site = Path(sys.prefix) / 'Lib/site-packages'
if not (game / 'StreetRacer.exe').is_file() or (game / 'data').exists():
    raise SystemExit('Start with a fresh PyInstaller build')
lic.mkdir()
for name in ['LICENSE', 'ASSETS_LICENSE.md', 'ASSETS.md', 'README.md',
             'CHANGELOG.md', 'BUILD.md']:
    shutil.copy(root / name, game)
files = subprocess.check_output(['git', 'ls-files', '-z', 'data', 'doc/screenshots'],
                                cwd=root).decode().split(chr(0))
for name in filter(None, files):
    if name.startswith('data/local/') or name.lower().endswith('.mp3'):
        raise ValueError(name)
    (game / name).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(root / name, game / name)
shutil.copy(Path(sys.base_prefix) / 'LICENSE.txt', lic / 'Python.txt')
shutil.copytree(site / 'numpy-2.5.5.dist-info/licenses', lic / 'NumPy')
shutil.copy(site / 'PyTMX-3.32.dist-info/LICENSE', lic / 'PyTMX.txt')
shutil.copy(site / 'pyinstaller-6.22.3.dist-info/licenses/COPYING.txt', lic / 'PyInstaller.txt')
for name in ['pygame-2.6.1.tar.gz', 'PyTMX-3.32.tar.gz', 'GPL-3.txt']:
    shutil.copy(out / name, lic)
with tarfile.open(lic / 'pygame-2.6.1.tar.gz') as src:
    for member in src:
        if member.isfile() and (member.name.startswith('pygame-2.6.1/docs/licenses/')
                                or member.name == 'pygame-2.6.1/docs/LGPL.txt'):
            (lic / Path(member.name).name).write_bytes(src.extractfile(member).read())
archive = out / 'StreetRacer-1.0.0-win64.zip'
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
    for file in sorted(game.rglob('*')):
        if file.is_file():
            z.write(file, file.relative_to(game.parent))
digest = hashlib.sha256(archive.read_bytes()).hexdigest()
(out / 'SHA256SUMS.txt').write_text(f'{digest}  {archive.name}\n', encoding='ascii')
print(digest)
