from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.models.ataques_lr import AtaqueLR
from app.schemas.ataques_lr import (
    AtaqueLRCreate,
    AtaqueLRResponse,
    AtaqueLRListResponse,
    AtaqueLRStats
)

router = APIRouter(
    prefix="/api/v1/ataques-sqli",
    tags=["Ataques SQLi"],
    responses={404: {"description": "No encontrado"}}
)


@router.get("/", response_model=AtaqueLRListResponse)
def get_ataques_sqli(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0, description="Registros a saltar"),
    limit: int = Query(100, ge=1, le=1000, description="Límite de registros"),
    severidad: Optional[str] = Query(None, description="Filtrar por severidad"),
    tecnica: Optional[str] = Query(None, description="Filtrar por técnica SQLi"),
    ip: Optional[str] = Query(None, description="Filtrar por IP de origen"),
    fecha_inicio: Optional[datetime] = Query(None, description="Fecha de inicio"),
    fecha_fin: Optional[datetime] = Query(None, description="Fecha de fin")
):
    """
    Obtener lista de ataques SQLi detectados por Logistic Regression.
    
    Permite filtrar por severidad, técnica, IP y rango de fechas.
    """
    query = db.query(AtaqueLR)
    
    # Aplicar filtros
    if severidad:
        query = query.filter(AtaqueLR.severidad == severidad.upper())
    if tecnica:
        query = query.filter(AtaqueLR.tecnica_sqli.ilike(f"%{tecnica}%"))
    if ip:
        query = query.filter(AtaqueLR.ip == ip)
    if fecha_inicio:
        query = query.filter(AtaqueLR.fecha_hora >= fecha_inicio)
    if fecha_fin:
        query = query.filter(AtaqueLR.fecha_hora <= fecha_fin)
    
    # Contar total
    total = query.count()
    
    # Obtener registros ordenados por fecha descendente
    ataques = query.order_by(desc(AtaqueLR.fecha_hora)).offset(skip).limit(limit).all()
    
    return AtaqueLRListResponse(
        total_count=total,
        ataques=ataques
    )


@router.get("/recientes", response_model=list[AtaqueLRResponse])
def get_ataques_sqli_recientes(
    db: Session = Depends(get_db),
    limit: int = Query(10, ge=1, le=50, description="Cantidad de ataques recientes")
):
    """
    Obtener los ataques SQLi más recientes.
    
    Útil para mostrar en el dashboard en tiempo real.
    """
    ataques = db.query(AtaqueLR)\
        .order_by(desc(AtaqueLR.fecha_hora))\
        .limit(limit)\
        .all()
    
    return ataques


@router.get("/estadisticas", response_model=AtaqueLRStats)
def get_estadisticas_sqli(
    db: Session = Depends(get_db),
    fecha_inicio: Optional[datetime] = Query(None, description="Fecha de inicio"),
    fecha_fin: Optional[datetime] = Query(None, description="Fecha de fin")
):
    """
    Obtener estadísticas de ataques SQLi.
    """
    query = db.query(AtaqueLR)
    
    if fecha_inicio:
        query = query.filter(AtaqueLR.fecha_hora >= fecha_inicio)
    if fecha_fin:
        query = query.filter(AtaqueLR.fecha_hora <= fecha_fin)
    
    # Total de ataques
    total = query.count()
    
    # Por severidad
    por_severidad_query = db.query(
        AtaqueLR.severidad,
        func.count(AtaqueLR.id).label("count")
    )
    if fecha_inicio:
        por_severidad_query = por_severidad_query.filter(AtaqueLR.fecha_hora >= fecha_inicio)
    if fecha_fin:
        por_severidad_query = por_severidad_query.filter(AtaqueLR.fecha_hora <= fecha_fin)
    por_severidad = por_severidad_query.group_by(AtaqueLR.severidad).all()
    
    # Por técnica
    por_tecnica_query = db.query(
        AtaqueLR.tecnica_sqli,
        func.count(AtaqueLR.id).label("count")
    )
    if fecha_inicio:
        por_tecnica_query = por_tecnica_query.filter(AtaqueLR.fecha_hora >= fecha_inicio)
    if fecha_fin:
        por_tecnica_query = por_tecnica_query.filter(AtaqueLR.fecha_hora <= fecha_fin)
    por_tecnica = por_tecnica_query.group_by(AtaqueLR.tecnica_sqli).all()
    
    # IPs más frecuentes
    ips_query = db.query(
        AtaqueLR.ip,
        func.count(AtaqueLR.id).label("count")
    )
    if fecha_inicio:
        ips_query = ips_query.filter(AtaqueLR.fecha_hora >= fecha_inicio)
    if fecha_fin:
        ips_query = ips_query.filter(AtaqueLR.fecha_hora <= fecha_fin)
    ips_frecuentes = ips_query.group_by(AtaqueLR.ip)\
        .order_by(desc("count"))\
        .limit(10)\
        .all()
    
    return AtaqueLRStats(
        total=total,
        por_severidad={s.severidad: s.count for s in por_severidad if s.severidad},
        por_tecnica={t.tecnica_sqli: t.count for t in por_tecnica if t.tecnica_sqli},
        ips_mas_frecuentes=[{"ip": ip.ip, "count": ip.count} for ip in ips_frecuentes if ip.ip]
    )


@router.get("/{ataque_id}", response_model=AtaqueLRResponse)
def get_ataque_sqli(
    ataque_id: int,
    db: Session = Depends(get_db)
):
    """
    Obtener un ataque SQLi específico por su ID.
    """
    ataque = db.query(AtaqueLR).filter(AtaqueLR.id == ataque_id).first()
    
    if not ataque:
        raise HTTPException(status_code=404, detail="Ataque SQLi no encontrado")
    
    return ataque


@router.post("/", response_model=AtaqueLRResponse, status_code=201)
def create_ataque_sqli(
    ataque: AtaqueLRCreate,
    db: Session = Depends(get_db)
):
    """
    Registrar un nuevo ataque SQLi detectado.
    
    Este endpoint es utilizado por el motor de IA para registrar detecciones.
    """
    db_ataque = AtaqueLR(**ataque.model_dump())
    db.add(db_ataque)
    db.commit()
    db.refresh(db_ataque)
    
    return db_ataque
