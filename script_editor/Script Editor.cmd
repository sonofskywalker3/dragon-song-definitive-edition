@echo off
rem Opens the Dragon Song script editor in your browser. Close this window to stop it.
cd /d "%~dp0.."
uv run python -m dsde.script_editor %*
pause
