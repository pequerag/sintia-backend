"""
SINTIA API - Sistema Inteligente de Monitoreo en Tiempo Real
para la Detección de Ataques a Redes, Servidores e Infraestructuras Críticas
mediante Inteligencia Artificial.

Universidad de la Empresa - 2025
Equipo: Juliana Cuadro, Germán Pequera, Florencia Sugasti
Tutor: Mag. Angel Caffa
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config import get_settings
from app.database import engine, Base
from app.routers import (
    anomalias_router,
    ataques_lr_router,
    ataques_rf_router,
    telemetria_router
)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Gestión del ciclo de vida de la aplicación.
    Se ejecuta al iniciar y al cerrar la aplicación.
    """
    # Startup: Crear tablas si no existen (solo en desarrollo)
    if settings.DEBUG:
        Base.metadata.create_all(bind=engine)
    
    yield
    
    # Shutdown: Limpiar recursos si es necesario
    pass


# Crear instancia de FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers
app.include_router(anomalias_router)
app.include_router(ataques_lr_router)
app.include_router(ataques_rf_router)
app.include_router(telemetria_router)


@app.get("/", tags=["Root"])
def root():
    """
    Endpoint raíz - Información básica de la API.
    """
    return {
        "nombre": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "descripcion": settings.APP_DESCRIPTION,
        "documentacion": "/docs",
        "estado": "activo"
    }


@app.get("/health", tags=["Health"])
def health_check():
    """
    Endpoint de health check para verificar el estado del servicio.
    """
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION
    }


@app.get("/api/v1/resumen", tags=["Dashboard"])
def get_resumen_dashboard():
    """
    Obtener resumen general para el dashboard principal.
    
    Este endpoint proporciona un resumen rápido de todas las métricas
    importantes del sistema SINTIA.
    """
    from sqlalchemy.orm import Session
    from sqlalchemy import func
    from app.database import SessionLocal
    from app.models import Anomalia, AtaqueLR, AtaqueRF, TelemetriaSistema
    
    db = SessionLocal()
    try:
        # Contar anomalías activas
        anomalias_activas = db.query(func.count(Anomalia.id))\
            .filter(Anomalia.estado == "ACTIVA").scalar() or 0
        
        # Contar ataques SQLi del día
        from datetime import datetime, timedelta
        hoy = datetime.utcnow().date()
        ataques_sqli_hoy = db.query(func.count(AtaqueLR.id))\
            .filter(func.date(AtaqueLR.fecha_hora) == hoy).scalar() or 0
        
        # Contar ataques de red del día
        ataques_red_hoy = db.query(func.count(AtaqueRF.id))\
            .filter(func.date(AtaqueRF.fecha_hora) == hoy).scalar() or 0
        
        # Última telemetría
        ultima_telemetria = db.query(TelemetriaSistema)\
            .order_by(TelemetriaSistema.fecha_hora.desc()).first()
        
        return {
            "anomalias": {
                "activas": anomalias_activas,
                "total": db.query(func.count(Anomalia.id)).scalar() or 0
            },
            "ataques_sqli": {
                "hoy": ataques_sqli_hoy,
                "total": db.query(func.count(AtaqueLR.id)).scalar() or 0
            },
            "ataques_red": {
                "hoy": ataques_red_hoy,
                "total": db.query(func.count(AtaqueRF.id)).scalar() or 0
            },
            "telemetria": {
                "cpu_actual": ultima_telemetria.cpu_pct if ultima_telemetria else None,
                "ram_actual": ultima_telemetria.ram_pct if ultima_telemetria else None,
                "ultimo_registro": ultima_telemetria.fecha_hora.isoformat() if ultima_telemetria else None
            }
        }
    finally:
        db.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
