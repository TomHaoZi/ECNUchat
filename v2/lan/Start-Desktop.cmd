@echo off
setlocal
pushd "%~dp0..\.."
set "desktopPython=%CD%\.venv\Scripts\pythonw.exe"
if exist "%CD%\.venv\Lib\site-packages\PySide6\QtWebEngineWidgets.pyd" if exist "%desktopPython%" goto launch
rem An isolated git worktree may use the already installed Qt dependencies
rem from the original checkout. The source and working directory stay here.
for /f "delims=" %%G in ('git rev-parse --path-format^=absolute --git-common-dir 2^>nul') do set "desktopPython=%%G\..\.venv\Scripts\pythonw.exe"
if exist "%desktopPython%" for %%P in ("%desktopPython%") do if exist "%%~dpP..\Lib\site-packages\PySide6\QtWebEngineWidgets.pyd" goto launch
echo Install the desktop dependencies in this checkout:
echo py -3 -m venv .venv
echo .venv\Scripts\python.exe -m pip install -r requirements.txt
popd
pause
exit /b 1
:launch
start "" "%desktopPython%" -m src.gui %*
popd
