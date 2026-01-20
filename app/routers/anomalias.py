from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.models.anomalias import Anomalia
from app.schemas.anomalias import (
    AnomaliaCreate,
    AnomaliaUpdate,
    AnomaliaResponse,
    AnomaliaListResponse
)

router = APIRouter(
    prefix="/api/v1/anomalias",
    tags=["Anomalías"],
    responses={404: {"description": "No encontrado"}}
)


@router.get("/", response_model=AnomaliaListResponse)
def get_anomalias(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0, description="Registros a saltar"),
    limit: int = Query(100, ge=1, le=1000, description="Límite de registros"),
    severidad: Optional[str] = Query(None, description="Filtrar por severidad (BAJA, MEDIA, ALTA)"),
    estado: Optional[str] = Query(None, description="Filtrar por estado (ACTIVA, RESUELTA)"),
    ip_origen: Optional[str] = Query(None, description="Filtrar por IP de origen"),
    fecha_inicio: Optional[datetime] = Query(None, description="Fecha de inicio"),
    fecha_fin: Optional[datetime] = Query(None, description="Fecha de fin")
):
    """
    Obtener lista de anomalías detectadas por IsolationForest.
    
    Permite filtrar por severidad, estado, IP de origen y rango de fechas.
    """
    query = db.query(Anomalia)
    
    # Aplicar filtros
    if severidad:
        query = query.filter(Anomalia.severidad == severidad.upper())
    if estado:
        query = query.filter(Anomalia.estado == estado.upper())
    if ip_origen:
        query = query.filter(Anomalia.ip_origen == ip_origen)
    if fecha_inicio:
        query = query.filter(Anomalia.fecha_hora >= fecha_inicio)
    if fecha_fin:
        query = query.filter(Anomalia.fecha_hora <= fecha_fin)
    
    # Contar total
    total = query.count()
    
    # Obtener registros ordenados por fecha descendente
    anomalias = query.order_by(desc(Anomalia.fecha_hora)).offset(skip).limit(limit).all()
    
    return AnomaliaListResponse(
        total_count=total,
        anomalias=anomalias
    )


@router.get("/recientes", response_model=list[AnomaliaResponse])
def get_anomalias_recientes(
    db: Session = Depends(get_db),
    limit: int = Query(10, ge=1, le=50, description="Cantidad de anomalías recientes")
):
    """
    Obtener las anomalías más recientes.
    
    Útil para mostrar en el dashboard en tiempo real.
    """
    anomalias = db.query(Anomalia)\
        .order_by(desc(Anomalia.fecha_hora))\
        .limit(limit)\
        .all()
    
    return anomalias


@router.get("/estadisticas")
def get_estadisticas_anomalias(
    db: Session = Depends(get_db),
    periodo: str = Query("day", description="Período: hour, day, week, month")
):
    """
    Obtener estadísticas de anomalías agrupadas.
    """
    # Contar por severidad
    por_severidad = db.query(
        Anomalia.severidad,
        func.count(Anomalia.id).label("count")
    ).group_by(Anomalia.severidad).all()
    
    # Contar por estado
    por_estado = db.query(
        Anomalia.estado,
        func.count(Anomalia.id).label("count")
    ).group_by(Anomalia.estado).all()
    
    # Total de anomalías
    total = db.query(func.count(Anomalia.id)).scalar()
    
    # Score promedio
    score_promedio = db.query(func.avg(Anomalia.score_modelo)).scalar()
    
    return {
        "total": total,
        "score_promedio": round(score_promedio, 4) if score_promedio else None,
        "por_severidad": {s.severidad: s.count for s in por_severidad if s.severidad},
        "por_estado": {e.estado: e.count for e in por_estado if e.estado}
    }


@router.get("/{anomalia_id}", response_model=AnomaliaResponse)
def get_anomalia(
    anomalia_id: int,
    db: Session = Depends(get_db)
):
    """
    Obtener una anomalía específica por su ID.
    """
    anomalia = db.query(Anomalia).filter(Anomalia.id == anomalia_id).first()
    
    if not anomalia:
        raise HTTPException(status_code=404, detail="Anomalía no encontrada")
    
    return anomalia


@router.post("/", response_model=AnomaliaResponse, status_code=201)
def create_anomalia(
    anomalia: AnomaliaCreate,
    db: Session = Depends(get_db)
):
    """
    Registrar una nueva anomalía detectada.
    
    Este endpoint es utilizado por el motor de IA para registrar detecciones.
    """
    db_anomalia = Anomalia(**anomalia.model_dump())
    db.add(db_anomalia)
    db.commit()
    db.refresh(db_anomalia)
    
    return db_anomalia


@router.patch("/{anomalia_id}", response_model=AnomaliaResponse)
def update_anomalia(
    anomalia_id: int,
    anomalia_update: AnomaliaUpdate,
    db: Session = Depends(get_db)
):
    """
    Actualizar el estado u observaciones de una anomalía.
    """
    db_anomalia = db.query(Anomalia).filter(Anomalia.id == anomalia_id).first()
    
    if not db_anomalia:
        raise HTTPException(status_code=404, detail="Anomalía no encontrada")
    
    # Actualizar solo los campos proporcionados
    update_data = anomalia_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_anomalia, field, value)
    
    db.commit()
    db.refresh(db_anomalia)
    
    return db_anomalia
