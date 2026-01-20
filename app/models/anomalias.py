from sqlalchemy import Column, Integer, BigInteger, String, Double, Text, TIMESTAMP
from sqlalchemy.sql import func
from app.database import Base


class Anomalia(Base):
    """
    Modelo para la tabla Anomalias.
    Almacena las anomalías detectadas por el modelo IsolationForest.
    """
    __tablename__ = "Anomalias"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    window_start = Column(BigInteger, nullable=False)
    window_end = Column(BigInteger, nullable=False)
    total_pkts = Column(Integer)
    total_bytes = Column(BigInteger)
    pkts_s = Column(Double)
    bytes_per_pkt = Column(Double)
    syn_ratio = Column(Double)
    unique_src_ips = Column(Integer)
    unique_dst_ports = Column(Integer)
    delta_dst_ports = Column(Integer)
    tcp_ratio = Column(Double)
    udp_ratio = Column(Double)
    avg_ttl = Column(Double)
    ttl_std = Column(Double)
    ip_origen = Column(String(45))
    ip_destino = Column(String(45))
    fecha_hora = Column(TIMESTAMP, server_default=func.current_timestamp())
    score_modelo = Column(Double)
    umbral_modelo = Column(Double)
    severidad = Column(String(10))
    modelo_ia = Column(String(50))
    estado = Column(String(20))
    observaciones = Column(Text)
