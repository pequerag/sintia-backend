from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class TelemetriaBase(BaseModel):
    """Schema base para Telemetría del Sistema"""
    fecha_hora: datetime
    cpu_pct: Optional[float] = None
    ram_pct: Optional[float] = None
    disco_root: Optional[float] = None
    ip_equipo: Optional[str] = Field(None, max_length=45)


class TelemetriaCreate(TelemetriaBase):
    """Schema para crear un nuevo registro de telemetría"""
    pass


class TelemetriaResponse(TelemetriaBase):
    """Schema de respuesta para Telemetría"""
    id: int
    
    class Config:
        from_attributes = True


class TelemetriaListResponse(BaseModel):
    """Schema para lista paginada de telemetría"""
    total_count: int
    registros: list[TelemetriaResponse]


class TelemetriaResumen(BaseModel):
    """Resumen de métricas de telemetría"""
    ip_equipo: str
    cpu_actual: Optional[float]
    cpu_promedio: Optional[float]
    cpu_max: Optional[float]
    ram_actual: Optional[float]
    ram_promedio: Optional[float]
    ram_max: Optional[float]
    disco_actual: Optional[float]
    ultimo_registro: datetime


class MetricaHistorial(BaseModel):
    """Punto de dato histórico para gráficos"""
    timestamp: datetime
    value: float


class TelemetriaHistorial(BaseModel):
    """Historial de métricas para gráficos"""
    ip_equipo: str
    metric_type: str
    data_points: list[MetricaHistorial]
