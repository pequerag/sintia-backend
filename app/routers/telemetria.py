from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import Optional
from datetime import datetime, timedelta

from app.database import get_db
from app.models.telemetria import TelemetriaSistema
from app.schemas.telemetria import (
    TelemetriaCreate,
    TelemetriaResponse,
    TelemetriaListResponse,
    TelemetriaResumen,
    TelemetriaHistorial,
    MetricaHistorial
)

router = APIRouter(
    prefix="/api/v1/telemetria",
    tags=["Telemetría del Sistema"],
    responses={404: {"description": "No encontrado"}}
)


@router.get("/", response_model=TelemetriaListResponse)
def get_telemetria(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0, description="Registros a saltar"),
    limit: int = Query(100, ge=1, le=1000, description="Límite de registros"),
    ip_equipo: Optional[str] = Query(None, description="Filtrar por IP del equipo"),
    fecha_inicio: Optional[datetime] = Query(None, description="Fecha de inicio"),
    fecha_fin: Optional[datetime] = Query(None, description="Fecha de fin")
):
    """
    Obtener registros de telemetría del sistema.
    
    Incluye métricas de CPU, RAM y disco.
    """
    query = db.query(TelemetriaSistema)
    
    # Aplicar filtros
    if ip_equipo:
        query = query.filter(TelemetriaSistema.ip_equipo == ip_equipo)
    if fecha_inicio:
        query = query.filter(TelemetriaSistema.fecha_hora >= fecha_inicio)
    if fecha_fin:
        query = query.filter(TelemetriaSistema.fecha_hora <= fecha_fin)
    
    # Contar total
    total = query.count()
    
    # Obtener registros ordenados por fecha descendente
    registros = query.order_by(desc(TelemetriaSistema.fecha_hora)).offset(skip).limit(limit).all()
    
    return TelemetriaListResponse(
        total_count=total,
        registros=registros
    )


@router.get("/actual", response_model=list[TelemetriaResumen])
def get_telemetria_actual(
    db: Session = Depends(get_db)
):
    """
    Obtener el resumen de telemetría actual por cada equipo monitoreado.
    
    Devuelve las métricas más recientes y promedios.
    """
    # Obtener IPs únicas
    ips = db.query(TelemetriaSistema.ip_equipo).distinct().all()
    
    resumenes = []
    for (ip,) in ips:
        if not ip:
            continue
            
        # Último registro
        ultimo = db.query(TelemetriaSistema)\
            .filter(TelemetriaSistema.ip_equipo == ip)\
            .order_by(desc(TelemetriaSistema.fecha_hora))\
            .first()
        
        # Promedios y máximos (última hora)
        hace_una_hora = datetime.utcnow() - timedelta(hours=1)
        stats = db.query(
            func.avg(TelemetriaSistema.cpu_pct).label("cpu_avg"),
            func.max(TelemetriaSistema.cpu_pct).label("cpu_max"),
            func.avg(TelemetriaSistema.ram_pct).label("ram_avg"),
            func.max(TelemetriaSistema.ram_pct).label("ram_max")
        ).filter(
            TelemetriaSistema.ip_equipo == ip,
            TelemetriaSistema.fecha_hora >= hace_una_hora
        ).first()
        
        resumenes.append(TelemetriaResumen(
            ip_equipo=ip,
            cpu_actual=ultimo.cpu_pct if ultimo else None,
            cpu_promedio=round(stats.cpu_avg, 2) if stats.cpu_avg else None,
            cpu_max=stats.cpu_max,
            ram_actual=ultimo.ram_pct if ultimo else None,
            ram_promedio=round(stats.ram_avg, 2) if stats.ram_avg else None,
            ram_max=stats.ram_max,
            disco_actual=ultimo.disco_root if ultimo else None,
            ultimo_registro=ultimo.fecha_hora if ultimo else datetime.utcnow()
        ))
    
    return resumenes


@router.get("/historial", response_model=TelemetriaHistorial)
def get_historial_metrica(
    db: Session = Depends(get_db),
    ip_equipo: str = Query(..., description="IP del equipo"),
    metric_type: str = Query(..., description="Tipo de métrica: cpu, ram, disco"),
    fecha_inicio: Optional[datetime] = Query(None, description="Fecha de inicio"),
    fecha_fin: Optional[datetime] = Query(None, description="Fecha de fin"),
    limit: int = Query(100, ge=1, le=1000, description="Límite de puntos de datos")
):
    """
    Obtener historial de una métrica específica para gráficos.
    
    Tipos de métrica: cpu, ram, disco
    """
    # Validar tipo de métrica
    metric_column = {
        "cpu": TelemetriaSistema.cpu_pct,
        "ram": TelemetriaSistema.ram_pct,
        "disco": TelemetriaSistema.disco_root
    }.get(metric_type.lower())
    
    if not metric_column:
        raise HTTPException(
            status_code=400, 
            detail="Tipo de métrica inválido. Use: cpu, ram, disco"
        )
    
    query = db.query(
        TelemetriaSistema.fecha_hora,
        metric_column.label("value")
    ).filter(TelemetriaSistema.ip_equipo == ip_equipo)
    
    if fecha_inicio:
        query = query.filter(TelemetriaSistema.fecha_hora >= fecha_inicio)
    if fecha_fin:
        query = query.filter(TelemetriaSistema.fecha_hora <= fecha_fin)
    
    registros = query.order_by(TelemetriaSistema.fecha_hora).limit(limit).all()
    
    data_points = [
        MetricaHistorial(timestamp=r.fecha_hora, value=r.value or 0)
        for r in registros
    ]
    
    return TelemetriaHistorial(
        ip_equipo=ip_equipo,
        metric_type=metric_type,
        data_points=data_points
    )


@router.get("/estadisticas")
def get_estadisticas_telemetria(
    db: Session = Depends(get_db),
    ip_equipo: Optional[str] = Query(None, description="Filtrar por IP del equipo")
):
    """
    Obtener estadísticas generales de telemetría.
    """
    query = db.query(TelemetriaSistema)
    
    if ip_equipo:
        query = query.filter(TelemetriaSistema.ip_equipo == ip_equipo)
    
    # Estadísticas generales
    stats = db.query(
        func.count(TelemetriaSistema.id).label("total_registros"),
        func.avg(TelemetriaSistema.cpu_pct).label("cpu_promedio"),
        func.max(TelemetriaSistema.cpu_pct).label("cpu_max"),
        func.min(TelemetriaSistema.cpu_pct).label("cpu_min"),
        func.avg(TelemetriaSistema.ram_pct).label("ram_promedio"),
        func.max(TelemetriaSistema.ram_pct).label("ram_max"),
        func.min(TelemetriaSistema.ram_pct).label("ram_min")
    )
    
    if ip_equipo:
        stats = stats.filter(TelemetriaSistema.ip_equipo == ip_equipo)
    
    result = stats.first()
    
    # Cantidad de equipos monitoreados
    equipos = db.query(func.count(func.distinct(TelemetriaSistema.ip_equipo))).scalar()
    
    return {
        "total_registros": result.total_registros,
        "equipos_monitoreados": equipos,
        "cpu": {
            "promedio": round(result.cpu_promedio, 2) if result.cpu_promedio else None,
            "maximo": result.cpu_max,
            "minimo": result.cpu_min
        },
        "ram": {
            "promedio": round(result.ram_promedio, 2) if result.ram_promedio else None,
            "maximo": result.ram_max,
            "minimo": result.ram_min
        }
    }


@router.get("/{registro_id}", response_model=TelemetriaResponse)
def get_registro_telemetria(
    registro_id: int,
    db: Session = Depends(get_db)
):
    """
    Obtener un registro de telemetría específico por su ID.
    """
    registro = db.query(TelemetriaSistema).filter(TelemetriaSistema.id == registro_id).first()
    
    if not registro:
        raise HTTPException(status_code=404, detail="Registro no encontrado")
    
    return registro


@router.post("/", response_model=TelemetriaResponse, status_code=201)
def create_telemetria(
    telemetria: TelemetriaCreate,
    db: Session = Depends(get_db)
):
    """
    Registrar nuevas métricas de telemetría.
    
    Este endpoint es utilizado por los agentes de monitoreo.
    """
    db_telemetria = TelemetriaSistema(**telemetria.model_dump())
    db.add(db_telemetria)
    db.commit()
    db.refresh(db_telemetria)
    
    return db_telemetria
