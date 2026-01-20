# SINTIA Backend API

**Sistema Inteligente de Monitoreo en Tiempo Real para la Detección de Ataques a Redes, Servidores e Infraestructuras Críticas mediante Inteligencia Artificial.**

> 🎓 Proyecto de Tesis - Universidad de la Empresa (UDE) - 2025

## 📋 Descripción

API REST desarrollada con FastAPI que proporciona los endpoints necesarios para el sistema de monitoreo SINTIA. Permite consultar y registrar:

- **Anomalías**: Detecciones del modelo IsolationForest
- **Ataques SQLi**: Inyecciones SQL detectadas por Logistic Regression
- **Ataques de Red**: Escaneos y SYN Floods detectados por Random Forest
- **Telemetría**: Métricas de CPU, RAM y disco del sistema

---

## 🚀 Inicio Rápido (Docker)

### Requisitos previos

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) instalado y corriendo
- Git (opcional, para clonar el repositorio)

### Pasos para ejecutar

```bash
# 1. Clonar o descargar el proyecto
git clone <URL_DEL_REPOSITORIO>
cd sintia-backend

# 2. Copiar archivo de configuración
copy .env.example .env        # Windows
# cp .env.example .env        # Linux/Mac

# 3. Levantar todos los servicios
docker-compose up -d

# 4. ¡Listo! Acceder a:
# - API Docs: http://localhost:8000/docs
# - phpMyAdmin: http://localhost:8080 (user: root, pass: sintia2025)
```

### Comandos útiles

```bash
# Ver estado de los servicios
docker-compose ps

# Ver logs de la API
docker-compose logs -f api

# Detener servicios
docker-compose down

# Reiniciar servicios
docker-compose restart

# Reconstruir después de cambios en el código
docker-compose up -d --build
```

---

## 🔧 Instalación sin Docker (Desarrollo local)

### 1. Clonar el repositorio

```bash
git clone <repositorio>
cd sintia-backend
```

### 2. Crear entorno virtual

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# o en Windows:
venv\Scripts\activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Copiar el archivo de ejemplo y editarlo:

```bash
cp .env.example .env
```

Editar `.env` con los valores correctos:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=tu_password
DB_NAME=triatek
SECRET_KEY=tu-clave-secreta-segura
```

### 5. Crear la base de datos

Ejecutar el script SQL proporcionado:

```bash
mysql -u root -p < BD_Back_End.sql
```

## Ejecución

### Desarrollo

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Producción

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## Documentación de la API

Una vez ejecutada la API, acceder a:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## Endpoints Principales

### Anomalías (`/api/v1/anomalias`)

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/` | Listar anomalías con filtros |
| GET | `/recientes` | Obtener anomalías más recientes |
| GET | `/estadisticas` | Estadísticas de anomalías |
| GET | `/{id}` | Obtener anomalía por ID |
| POST | `/` | Crear nueva anomalía |
| PATCH | `/{id}` | Actualizar estado de anomalía |

### Ataques SQLi (`/api/v1/ataques-sqli`)

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/` | Listar ataques SQLi con filtros |
| GET | `/recientes` | Obtener ataques más recientes |
| GET | `/estadisticas` | Estadísticas de ataques |
| GET | `/{id}` | Obtener ataque por ID |
| POST | `/` | Registrar nuevo ataque |

### Ataques de Red (`/api/v1/ataques-red`)

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/` | Listar ataques de red con filtros |
| GET | `/recientes` | Obtener ataques más recientes |
| GET | `/estadisticas` | Estadísticas de ataques |
| GET | `/{id}` | Obtener ataque por ID |
| POST | `/` | Registrar nuevo ataque |

### Telemetría (`/api/v1/telemetria`)

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/` | Listar registros de telemetría |
| GET | `/actual` | Obtener métricas actuales |
| GET | `/historial` | Obtener historial para gráficos |
| GET | `/estadisticas` | Estadísticas generales |
| GET | `/{id}` | Obtener registro por ID |
| POST | `/` | Registrar nuevas métricas |

### Dashboard (`/api/v1/resumen`)

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/v1/resumen` | Resumen general del sistema |

## 📂 Estructura del Proyecto

```
sintia-backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # Punto de entrada de la aplicación
│   ├── config.py            # Configuración y variables de entorno
│   ├── database.py          # Conexión a la base de datos
│   ├── models/              # Modelos SQLAlchemy
│   │   ├── anomalias.py
│   │   ├── ataques_lr.py
│   │   ├── ataques_rf.py
│   │   └── telemetria.py
│   ├── schemas/             # Schemas Pydantic (validación)
│   │   ├── anomalias.py
│   │   ├── ataques_lr.py
│   │   ├── ataques_rf.py
│   │   └── telemetria.py
│   └── routers/             # Endpoints de la API
│       ├── anomalias.py
│       ├── ataques_lr.py
│       ├── ataques_rf.py
│       └── telemetria.py
├── init-db/
│   └── 01-schema.sql        # Script SQL inicial (se ejecuta automáticamente)
├── docker-compose.yml       # Orquestación de servicios Docker
├── Dockerfile               # Imagen de la API
├── requirements.txt         # Dependencias Python
├── .env.example             # Variables de entorno (plantilla)
└── README.md
```

---

## ⚠️ Solución de Problemas

### Puerto 3306 en uso
Si MySQL local está corriendo, editar `docker-compose.yml`:
```yaml
ports:
  - "3307:3306"  # Cambiar 3306 por 3307
```

### Docker no arranca
1. Verificar que Docker Desktop esté corriendo (ícono en bandeja del sistema)
2. Ejecutar CMD como Administrador

### Error de conexión a la base de datos
```bash
# Verificar que MySQL esté healthy
docker-compose ps

# Ver logs de MySQL
docker-compose logs db
```

### Reconstruir todo desde cero
```bash
docker-compose down -v    # -v elimina los volúmenes (datos)
docker-compose up -d --build
```

---

## 🛠️ Desarrollo con Claude Code

### Instalar Claude Code
```bash
npm install -g @anthropic-ai/claude-code
```

### Configurar API Key (Windows)
```cmd
setx ANTHROPIC_API_KEY "sk-ant-tu-api-key"
```

### Usar en el proyecto
```bash
cd D:\sintia-backend
claude
```

---

## Equipo

- **Juliana Cuadro**
- **Germán Pequera**
- **Florencia Sugasti**

**Tutor**: Mag. Angel Caffa  
**Coordinador**: Mag. Daniel Jenci

## Universidad

Universidad de la Empresa  
Montevideo, Uruguay - 2025

## Licencia

Este proyecto es parte del trabajo de tesis para la Licenciatura/Ingeniería en Informática.
