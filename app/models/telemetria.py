from sqlalchemy import Column, Integer, String, Double, TIMESTAMP
from app.database import Base


class TelemetriaSistema(Base):
    """
    Modelo para la tabla TelemetriaSistema.
    Almacena las métricas del sistema (CPU, RAM, Disco).
    """
    __tablename__ = "TelemetriaSistema"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    fecha_hora = Column(TIMESTAMP, nullable=False)
    cpu_pct = Column(Double)
    ram_pct = Column(Double)
    disco_root = Column(Double)
    ip_equipo = Column(String(45))
