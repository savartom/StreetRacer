# Сборка StreetRacer 1.0.0 для Windows x64

Понадобятся Python 3.13 x64, Git, MinGW-w64 с GCC в PATH и PowerShell. Команды запускаются в корне чистой рабочей копии. Используйте пустую папку для результата. Игра хранит рекорды в data/local рядом с EXE.

~~~powershell
$out = Join-Path $PWD 'dist'
python -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -r requirements.txt pyinstaller==6.22.3
& $py build_native.py
& $py -m unittest test_game
& $py -m PyInstaller --onedir --windowed --name StreetRacer --specpath "$out" --workpath "$out\work" --distpath "$out\dist" --add-binary "$PWD/build/native/streetroad_v5.dll:build/native" --exclude-module tkinter portable.py
foreach ($pkg in 'pygame/2.6.1','pytmx/3.32') {
    $file = (Invoke-RestMethod "https://pypi.org/pypi/$pkg/json").urls | Where-Object packagetype -eq sdist
    $dest = Join-Path $out $file.filename
    Invoke-WebRequest $file.url -OutFile $dest
    if ((Get-FileHash $dest).Hash -ne $file.digests.sha256) { throw 'SHA256 mismatch' }
}
Invoke-WebRequest https://www.gnu.org/licenses/gpl-3.0.txt -OutFile "$out\GPL-3.txt"
& $py package_windows.py "$out"
Expand-Archive "$out\StreetRacer-1.0.0-win64.zip" "$out\check"
& "$out\check\StreetRacer\StreetRacer.exe" --self-test | Out-Null
if ($LASTEXITCODE) { throw 'Self-test failed' }
~~~

Для замены библиотеки установите её изменённую версию в окружение перед запуском PyInstaller. Обновите пути к лицензиям, архивы исходников и сведения о версиях в упаковщике. Самопроверка запускает SDL без окна, загружает музыку и рисует кадр Харуны с нативным ускорением.
