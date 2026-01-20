from sqlalchemy import Column, Integer, BigInteger, String, Double, TIMESTAMP
from sqlalchemy.sql import func
from app.database import Base


class AtaqueRF(Base):
    """
    Modelo para la tabla AtaquesRF.
    Almacena los ataques de red (SCAN, SYN_FLOOD) detectados por Random Forest.
    """
    __tablename__ = "AtaquesRF"
    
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
    clasificacion_probable = Column(String(20))
    confianza = Column(Double)
    indicador_alerta = Column(String(100))
    fecha_hora = Column(TIMESTAMP, server_default=func.current_timestamp())
