from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class AnomaliaBase(BaseModel):
    """Schema base para Anomalía"""
    window_start: int
    window_end: int
    total_pkts: Optional[int] = None
    total_bytes: Optional[int] = None
    pkts_s: Optional[float] = None
    bytes_per_pkt: Optional[float] = None
    syn_ratio: Optional[float] = None
    unique_src_ips: Optional[int] = None
    unique_dst_ports: Optional[int] = None
    delta_dst_ports: Optional[int] = None
    tcp_ratio: Optional[float] = None
    udp_ratio: Optional[float] = None
    avg_ttl: Optional[float] = None
    ttl_std: Optional[float] = None
    ip_origen: Optional[str] = Field(None, max_length=45)
    ip_destino: Optional[str] = Field(None, max_length=45)
    score_modelo: Optional[float] = None
    umbral_modelo: Optional[float] = None
    severidad: Optional[str] = Field(None, max_length=10)
    modelo_ia: Optional[str] = Field(None, max_length=50)
    estado: Optional[str] = Field(None, max_length=20)
    observaciones: Optional[str] = None


class AnomaliaCreate(AnomaliaBase):
    """Schema para crear una nueva anomalía"""
    pass


class AnomaliaUpdate(BaseModel):
    """Schema para actualizar una anomalía"""
    estado: Optional[str] = Field(None, max_length=20)
    observaciones: Optional[str] = None


class AnomaliaResponse(AnomaliaBase):
    """Schema de respuesta para Anomalía"""
    id: int
    fecha_hora: datetime
    
    class Config:
        from_attributes = True


class AnomaliaListResponse(BaseModel):
    """Schema para lista paginada de anomalías"""
    total_count: int
    anomalias: list[AnomaliaResponse]
