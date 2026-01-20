#!/bin/bash
# ======================================
# SINTIA Backend - Script de Setup
# ======================================
# Ejecutar: chmod +x setup.sh && ./setup.sh
# Requisito: Docker instalado y corriendo
# ======================================

echo ""
echo "============================================"
echo "   SINTIA Backend - Configuración Inicial"
echo "============================================"
echo ""

# Colores para mensajes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Verificar si Docker está corriendo
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}[ERROR]${NC} Docker no está corriendo."
    echo ""
    echo "Por favor:"
    echo "1. Instala Docker: https://docs.docker.com/get-docker/"
    echo "2. Inicia el servicio de Docker"
    echo "3. Ejecuta este script nuevamente"
    echo ""
    exit 1
fi

echo -e "${GREEN}[OK]${NC} Docker está corriendo"
echo ""

# Crear archivo .env si no existe
if [ ! -f .env ]; then
    echo -e "${YELLOW}[INFO]${NC} Creando archivo .env..."
    cp .env.example .env
    echo -e "${GREEN}[OK]${NC} Archivo .env creado"
else
    echo -e "${GREEN}[OK]${NC} Archivo .env ya existe"
fi

echo ""
echo -e "${YELLOW}[INFO]${NC} Levantando servicios Docker..."
echo "       Esto puede tardar unos minutos la primera vez..."
echo ""

docker-compose up -d

if [ $? -ne 0 ]; then
    echo ""
    echo -e "${RED}[ERROR]${NC} Hubo un problema al levantar los servicios."
    echo ""
    echo "Posibles soluciones:"
    echo "- Si el puerto 3306 está en uso, edita docker-compose.yml"
    echo "  y cambia '3306:3306' por '3307:3306'"
    echo "- Ejecuta con sudo si hay problemas de permisos"
    echo ""
    exit 1
fi

echo ""
echo "============================================"
echo "   INSTALACIÓN COMPLETADA CON ÉXITO!"
echo "============================================"
echo ""
echo "Servicios disponibles:"
echo ""
echo "  API Docs:    http://localhost:8000/docs"
echo "  phpMyAdmin:  http://localhost:8080"
echo "               (user: root, pass: sintia2025)"
echo ""
echo "Comandos útiles:"
echo ""
echo "  docker-compose ps          Ver estado"
echo "  docker-compose logs -f api Ver logs"
echo "  docker-compose down        Detener todo"
echo "  docker-compose up -d       Iniciar todo"
echo ""
echo "============================================"
echo ""

# Intentar abrir el navegador
if command -v xdg-open > /dev/null; then
    xdg-open http://localhost:8000/docs 2>/dev/null &
elif command -v open > /dev/null; then
    open http://localhost:8000/docs 2>/dev/null &
fi
