from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class AtaqueRFBase(BaseModel):
    """Schema base para Ataque de Red (Random Forest)"""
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
    clasificacion_probable: Optional[str] = Field(None, max_length=20)
    confianza: Optional[float] = None
    indicador_alerta: Optional[str] = Field(None, max_length=100)


class AtaqueRFCreate(AtaqueRFBase):
    """Schema para crear un nuevo ataque de red"""
    pass


class AtaqueRFResponse(AtaqueRFBase):
    """Schema de respuesta para Ataque de Red"""
    id: int
    fecha_hora: datetime
    
    class Config:
        from_attributes = True


class AtaqueRFListResponse(BaseModel):
    """Schema para lista paginada de ataques de red"""
    total_count: int
    ataques: list[AtaqueRFResponse]


class AtaqueRFStats(BaseModel):
    """Estadísticas de ataques de red"""
    total: int
    por_clasificacion: dict[str, int]
    confianza_promedio: float
    ips_origen_frecuentes: list[dict]
    ips_destino_frecuentes: list[dict]
