from sqlalchemy import Column, Integer, String, Text
from geoalchemy2 import Geometry
from database import Base

class Hotspot(Base):
    __tablename__ = "hotspots"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    geom = Column(Geometry("POLYGON", srid=4326))
