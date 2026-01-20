from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class AtaqueLRBase(BaseModel):
    """Schema base para Ataque SQLi (Logistic Regression)"""
    raw_log_line: str
    ip: Optional[str] = Field(None, max_length=45)
    method: Optional[str] = Field(None, max_length=10)
    url: Optional[str] = None
    endpoint: Optional[str] = Field(None, max_length=255)
    query_string: Optional[str] = None
    params: Optional[str] = Field(None, max_length=100)
    len_query: Optional[int] = None
    count_quote: Optional[int] = None
    count_pct: Optional[int] = None
    has_union: Optional[bool] = None
    has_sleep: Optional[bool] = None
    entropy: Optional[float] = None
    ua_is_sqlmap: Optional[bool] = None
    method_is_post: Optional[bool] = None
    proba: Optional[float] = None
    severidad: Optional[str] = Field(None, max_length=10)
    tecnica_sqli: Optional[str] = Field(None, max_length=50)


class AtaqueLRCreate(AtaqueLRBase):
    """Schema para crear un nuevo ataque SQLi"""
    pass


class AtaqueLRResponse(AtaqueLRBase):
    """Schema de respuesta para Ataque SQLi"""
    id: int
    fecha_hora: datetime
    
    class Config:
        from_attributes = True


class AtaqueLRListResponse(BaseModel):
    """Schema para lista paginada de ataques SQLi"""
    total_count: int
    ataques: list[AtaqueLRResponse]


class AtaqueLRStats(BaseModel):
    """Estadísticas de ataques SQLi"""
    total: int
    por_severidad: dict[str, int]
    por_tecnica: dict[str, int]
    ips_mas_frecuentes: list[dict]
