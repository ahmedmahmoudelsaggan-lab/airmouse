$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
py -3.12 -m venv .venv
if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 is required on the build PC.' }
& .\.venv\Scripts\python.exe -m pip install -e '.[dev]'
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
& .\.venv\Scripts\python.exe -m pytest -q
if ($LASTEXITCODE -ne 0) { throw 'Tests failed.' }
& .\.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --windowed --name AirMouse --icon airmouse/assets/airmouse.png --additional-hooks-dir scripts/hooks --collect-data airmouse --collect-all cv2_enumerate_cameras --collect-all mediapipe --collect-submodules pynput --paths . scripts/launch.py
if ($LASTEXITCODE -ne 0) { throw 'Packaging failed.' }
$report = Join-Path (Get-Location) 'build\packaged-smoke.json'
$process = Start-Process -FilePath '.\dist\AirMouse\AirMouse.exe' -ArgumentList @('--self-test', ('"' + $report + '"')) -PassThru
if (-not $process.WaitForExit(60000)) {
    $process.Kill()
    throw 'Packaged app self-test timed out.'
}
if (-not (Test-Path $report)) { throw 'Packaged app did not write its self-test result.' }
$result = Get-Content $report -Raw | ConvertFrom-Json
if ($process.ExitCode -ne 0 -or -not $result.ok) {
    Get-Content $report
    throw 'Packaged app self-test failed.'
}
Write-Output 'Packaged app self-test passed (Qt, camera enumeration, full hand model).'
$icon = Get-ChildItem -Path build -Filter '*.ico' -Recurse | Select-Object -First 1
if (-not $icon) { throw 'PyInstaller did not generate the Windows icon.' }
Copy-Item $icon.FullName 'build\airmouse.ico' -Force
$iscc = Get-Command ISCC.exe -ErrorAction SilentlyContinue
if ($iscc) { & $iscc.Source installer.iss }
elseif (Test-Path "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe") {
    & "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe" installer.iss
} else { throw 'Install Inno Setup 6 to create the installer. Portable build is in dist\AirMouse.' }
if ($LASTEXITCODE -ne 0) { throw 'Installer compilation failed.' }
