@echo off
setlocal
set "VBM=C:\Program Files\Oracle\VBoxManage.exe"
if not exist "%VBM%" set "VBM=C:\Program Files\Oracle\VirtualBox\VBoxManage.exe"
set "VM_NAME=NEXUS-NEW"

if not exist "%VBM%" (
    echo VirtualBox nao encontrado em: %VBM%
    echo Ajuste o caminho do VBoxManage.exe neste arquivo.
    pause
    exit /b 1
)

echo Iniciando VM %VM_NAME%...
"%VBM%" startvm "%VM_NAME%" --type gui
if errorlevel 1 (
    echo.
    echo Falha ao iniciar a VM. Verifique se a VM "%VM_NAME%" existe.
    "%VBM%" list vms
    pause
    exit /b 1
)

echo VM %VM_NAME% iniciada.
endlocal
