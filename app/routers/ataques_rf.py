from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.models.ataques_rf import AtaqueRF
from app.schemas.ataques_rf import (
    AtaqueRFCreate,
    AtaqueRFResponse,
    AtaqueRFListResponse,
    AtaqueRFStats
)

router = APIRouter(
    prefix="/api/v1/ataques-red",
    tags=["Ataques de Red"],
    responses={404: {"description": "No encontrado"}}
)


@router.get("/", response_model=AtaqueRFListResponse)
def get_ataques_red(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0, description="Registros a saltar"),
    limit: int = Query(100, ge=1, le=1000, description="Límite de registros"),
    clasificacion: Optional[str] = Query(None, description="Filtrar por clasificación (SCAN, SYN_FLOOD)"),
    ip_origen: Optional[str] = Query(None, description="Filtrar por IP de origen"),
    ip_destino: Optional[str] = Query(None, description="Filtrar por IP de destino"),
    confianza_min: Optional[float] = Query(None, ge=0, le=1, description="Confianza mínima"),
    fecha_inicio: Optional[datetime] = Query(None, description="Fecha de inicio"),
    fecha_fin: Optional[datetime] = Query(None, description="Fecha de fin")
):
    """
    Obtener lista de ataques de red detectados por Random Forest.
    
    Tipos de ataques detectados: SCAN (escaneo de puertos), SYN_FLOOD (denegación de servicio).
    """
    query = db.query(AtaqueRF)
    
    # Aplicar filtros
    if clasificacion:
        query = query.filter(AtaqueRF.clasificacion_probable == clasificacion.upper())
    if ip_origen:
        query = query.filter(AtaqueRF.ip_origen == ip_origen)
    if ip_destino:
        query = query.filter(AtaqueRF.ip_destino == ip_destino)
    if confianza_min is not None:
        query = query.filter(AtaqueRF.confianza >= confianza_min)
    if fecha_inicio:
        query = query.filter(AtaqueRF.fecha_hora >= fecha_inicio)
    if fecha_fin:
        query = query.filter(AtaqueRF.fecha_hora <= fecha_fin)
    
    # Contar total
    total = query.count()
    
    # Obtener registros ordenados por fecha descendente
    ataques = query.order_by(desc(AtaqueRF.fecha_hora)).offset(skip).limit(limit).all()
    
    return AtaqueRFListResponse(
        total_count=total,
        ataques=ataques
    )


@router.get("/recientes", response_model=list[AtaqueRFResponse])
def get_ataques_red_recientes(
    db: Session = Depends(get_db),
    limit: int = Query(10, ge=1, le=50, description="Cantidad de ataques recientes")
):
    """
    Obtener los ataques de red más recientes.
    
    Útil para mostrar en el dashboard en tiempo real.
    """
    ataques = db.query(AtaqueRF)\
        .order_by(desc(AtaqueRF.fecha_hora))\
        .limit(limit)\
        .all()
    
    return ataques


@router.get("/estadisticas", response_model=AtaqueRFStats)
def get_estadisticas_red(
    db: Session = Depends(get_db),
    fecha_inicio: Optional[datetime] = Query(None, description="Fecha de inicio"),
    fecha_fin: Optional[datetime] = Query(None, description="Fecha de fin")
):
    """
    Obtener estadísticas de ataques de red.
    """
    query = db.query(AtaqueRF)
    
    if fecha_inicio:
        query = query.filter(AtaqueRF.fecha_hora >= fecha_inicio)
    if fecha_fin:
        query = query.filter(AtaqueRF.fecha_hora <= fecha_fin)
    
    # Total de ataques
    total = query.count()
    
    # Por clasificación
    por_clasificacion_query = db.query(
        AtaqueRF.clasificacion_probable,
        func.count(AtaqueRF.id).label("count")
    )
    if fecha_inicio:
        por_clasificacion_query = por_clasificacion_query.filter(AtaqueRF.fecha_hora >= fecha_inicio)
    if fecha_fin:
        por_clasificacion_query = por_clasificacion_query.filter(AtaqueRF.fecha_hora <= fecha_fin)
    por_clasificacion = por_clasificacion_query.group_by(AtaqueRF.clasificacion_probable).all()
    
    # Confianza promedio
    confianza_query = db.query(func.avg(AtaqueRF.confianza))
    if fecha_inicio:
        confianza_query = confianza_query.filter(AtaqueRF.fecha_hora >= fecha_inicio)
    if fecha_fin:
        confianza_query = confianza_query.filter(AtaqueRF.fecha_hora <= fecha_fin)
    confianza_promedio = confianza_query.scalar() or 0
    
    # IPs origen más frecuentes
    ips_origen_query = db.query(
        AtaqueRF.ip_origen,
        func.count(AtaqueRF.id).label("count")
    )
    if fecha_inicio:
        ips_origen_query = ips_origen_query.filter(AtaqueRF.fecha_hora >= fecha_inicio)
    if fecha_fin:
        ips_origen_query = ips_origen_query.filter(AtaqueRF.fecha_hora <= fecha_fin)
    ips_origen = ips_origen_query.group_by(AtaqueRF.ip_origen)\
        .order_by(desc("count"))\
        .limit(10)\
        .all()
    
    # IPs destino más frecuentes
    ips_destino_query = db.query(
        AtaqueRF.ip_destino,
        func.count(AtaqueRF.id).label("count")
    )
    if fecha_inicio:
        ips_destino_query = ips_destino_query.filter(AtaqueRF.fecha_hora >= fecha_inicio)
    if fecha_fin:
        ips_destino_query = ips_destino_query.filter(AtaqueRF.fecha_hora <= fecha_fin)
    ips_destino = ips_destino_query.group_by(AtaqueRF.ip_destino)\
        .order_by(desc("count"))\
        .limit(10)\
        .all()
    
    return AtaqueRFStats(
        total=total,
        por_clasificacion={c.clasificacion_probable: c.count for c in por_clasificacion if c.clasificacion_probable},
        confianza_promedio=round(confianza_promedio, 4),
        ips_origen_frecuentes=[{"ip": ip.ip_origen, "count": ip.count} for ip in ips_origen if ip.ip_origen],
        ips_destino_frecuentes=[{"ip": ip.ip_destino, "count": ip.count} for ip in ips_destino if ip.ip_destino]
    )


@router.get("/{ataque_id}", response_model=AtaqueRFResponse)
def get_ataque_red(
    ataque_id: int,
    db: Session = Depends(get_db)
):
    """
    Obtener un ataque de red específico por su ID.
    """
    ataque = db.query(AtaqueRF).filter(AtaqueRF.id == ataque_id).first()
    
    if not ataque:
        raise HTTPException(status_code=404, detail="Ataque de red no encontrado")
    
    return ataque


@router.post("/", response_model=AtaqueRFResponse, status_code=201)
def create_ataque_red(
    ataque: AtaqueRFCreate,
    db: Session = Depends(get_db)
):
    """
    Registrar un nuevo ataque de red detectado.
    
    Este endpoint es utilizado por el motor de IA para registrar detecciones.
    """
    db_ataque = AtaqueRF(**ataque.model_dump())
    db.add(db_ataque)
    db.commit()
    db.refresh(db_ataque)
    
    return db_ataque
