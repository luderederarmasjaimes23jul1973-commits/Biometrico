@echo off
REM ============================================================================
REM DERMALOG Face Recognition - Web Server Launcher
REM Script para iniciar el servidor web
REM ============================================================================

setlocal enabledelayedexpansion

echo.
echo ============================================================================
echo   DERMALOG Face Recognition - Servidor Web
echo ============================================================================
echo.

REM Verificar Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python no está instalado o no está en PATH
    pause
    exit /b 1
)

echo [✓] Python encontrado
echo.

REM Opciones
echo Seleccione una opción:
echo 1. Iniciar servidor (localhost:8080)
echo 2. Iniciar servidor (público en puerto 8080)
echo 3. Iniciar con puerto personalizado
echo 4. Instalar dependencias
echo 5. Ver logs
echo.

set /p choice="Ingrese opción (1-5): "

if "%choice%"=="1" (
    echo.
    echo Iniciando servidor en http://127.0.0.1:8080
    echo Presione Ctrl+C para detener
    echo.
    python web_server.py
) else if "%choice%"=="2" (
    echo.
    echo Iniciando servidor público en puerto 8080
    echo Acceso desde: http://ESTA_MAQUINA:8080
    echo Presione Ctrl+C para detener
    echo.
    python web_server.py --public --port 8080
) else if "%choice%"=="3" (
    set /p port="Ingrese puerto: "
    echo.
    echo Iniciando servidor en puerto !port!
    echo Presione Ctrl+C para detener
    echo.
    python web_server.py --port !port!
) else if "%choice%"=="4" (
    echo.
    echo Instalando dependencias...
    python install_web_requirements.py
    echo.
    pause
) else if "%choice%"=="5" (
    echo.
    echo Mostrando últimas 50 líneas del log:
    echo.
    type web_server.log | findstr ".*" || echo No hay logs aún
    echo.
    pause
) else (
    echo Opción inválida
    pause
    exit /b 1
)

endlocal
