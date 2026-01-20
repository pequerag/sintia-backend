from app.routers.anomalias import router as anomalias_router
from app.routers.ataques_lr import router as ataques_lr_router
from app.routers.ataques_rf import router as ataques_rf_router
from app.routers.telemetria import router as telemetria_router

__all__ = [
    "anomalias_router",
    "ataques_lr_router",
    "ataques_rf_router",
    "telemetria_router"
]
