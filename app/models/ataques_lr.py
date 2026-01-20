from sqlalchemy import Column, Integer, String, Double, Text, Boolean, TIMESTAMP
from sqlalchemy.sql import func
from app.database import Base


class AtaqueLR(Base):
    """
    Modelo para la tabla AtaquesLR.
    Almacena los ataques de inyección SQL detectados por Logistic Regression.
    """
    __tablename__ = "AtaquesLR"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    raw_log_line = Column(Text, nullable=False)
    ip = Column(String(45))
    method = Column(String(10))
    url = Column(Text)
    endpoint = Column(String(255))
    query_string = Column(Text)
    params = Column(String(100))
    len_query = Column(Integer)
    count_quote = Column(Integer)
    count_pct = Column(Integer)
    has_union = Column(Boolean)
    has_sleep = Column(Boolean)
    entropy = Column(Double)
    ua_is_sqlmap = Column(Boolean)
    method_is_post = Column(Boolean)
    proba = Column(Double)
    severidad = Column(String(10))
    tecnica_sqli = Column(String(50))
    fecha_hora = Column(TIMESTAMP, server_default=func.current_timestamp())
