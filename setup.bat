@echo off
REM ======================================
REM SINTIA Backend - Script de Setup
REM ======================================
REM Ejecutar este archivo para configurar el proyecto
REM Requisito: Docker Desktop instalado y corriendo
REM ======================================

echo.
echo ============================================
echo    SINTIA Backend - Configuracion Inicial
echo ============================================
echo.

REM Verificar si Docker está corriendo
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker no esta corriendo.
    echo.
    echo Por favor:
    echo 1. Instala Docker Desktop desde https://www.docker.com/products/docker-desktop/
    echo 2. Inicia Docker Desktop
    echo 3. Espera a que el icono deje de decir "Starting..."
    echo 4. Ejecuta este script nuevamente
    echo.
    pause
    exit /b 1
)

echo [OK] Docker esta corriendo
echo.

REM Crear archivo .env si no existe
if not exist .env (
    echo [INFO] Creando archivo .env...
    copy .env.example .env >nul
    echo [OK] Archivo .env creado
) else (
    echo [OK] Archivo .env ya existe
)

echo.
echo [INFO] Levantando servicios Docker...
echo        Esto puede tardar unos minutos la primera vez...
echo.

docker-compose up -d

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Hubo un problema al levantar los servicios.
    echo         Revisa los mensajes de error arriba.
    echo.
    echo Posibles soluciones:
    echo - Si el puerto 3306 esta en uso, edita docker-compose.yml
    echo   y cambia "3306:3306" por "3307:3306"
    echo - Ejecuta este script como Administrador
    echo.
    pause
    exit /b 1
)

echo.
echo ============================================
echo    INSTALACION COMPLETADA CON EXITO!
echo ============================================
echo.
echo Servicios disponibles:
echo.
echo   API Docs:    http://localhost:8000/docs
echo   phpMyAdmin:  http://localhost:8080
echo                (user: root, pass: sintia2025)
echo.
echo Comandos utiles:
echo.
echo   docker-compose ps          Ver estado
echo   docker-compose logs -f api Ver logs
echo   docker-compose down        Detener todo
echo   docker-compose up -d       Iniciar todo
echo.
echo ============================================
echo.

REM Abrir el navegador automáticamente
echo Abriendo documentacion de la API en el navegador...
timeout /t 3 >nul
start http://localhost:8000/docs

pause
