@echo OFF

set "FullScriptPath=%~dp0"

python "%FullScriptPath%xiro_fix_rust.py" patch-prepare
if %errorlevel% neq 0 goto error

python %FullScriptPath%prepare.py %*
if %errorlevel% neq 0 goto error

exit /b

:error
echo FAILED
exit /b 1
