from fastapi import FastAPI, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
from pydantic import BaseModel
from typing import Optional
import json
import logging
import os

from database import engine, get_db, Base
from models import Hotspot

# 로그 폴더 생성
os.makedirs("logs", exist_ok=True)

# 로거 설정
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("logs/app.log"),  # 파일로 저장
        logging.StreamHandler()               # 콘솔에도 출력
    ]
)
logger = logging.getLogger(__name__)

# 앱 시작 시 테이블 자동 생성
Base.metadata.create_all(bind=engine)

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def read_root():
    return FileResponse("static/index.html")


@app.get("/health")
def health_check():
    return {"status": "ok"}


# 요청/응답 스키마
class HotspotCreate(BaseModel):
    name: str
    description: Optional[str] = None
    coordinates: list  # [[lng, lat], ...]

class HotspotUpdate(BaseModel):
    name: str
    description: Optional[str] = None


# 전체 조회
@app.get("/api/hotspots")
def get_hotspots(db: Session = Depends(get_db)):
    try:
        result = db.execute(text(
            "SELECT id, name, description, ST_AsGeoJSON(geom) as geom FROM hotspots"
        )).fetchall()
        logger.info(f"핫스팟 조회 - {len(result)}건")
        return [
            {
                "id": row.id,
                "name": row.name,
                "description": row.description,
                "coordinates": json.loads(row.geom)["coordinates"][0]
            }
            for row in result
        ]
    except Exception as e:
        logger.error(f"핫스팟 조회 실패 - {e}")
        raise


# 등록
@app.post("/api/hotspots")
def create_hotspot(hotspot: HotspotCreate, db: Session = Depends(get_db)):
    try:
        geojson = json.dumps({
            "type": "Polygon",
            "coordinates": [hotspot.coordinates]
        })
        result = db.execute(text(
            "INSERT INTO hotspots (name, description, geom) "
            "VALUES (:name, :description, ST_GeomFromGeoJSON(:geom)) RETURNING id"
        ), {"name": hotspot.name, "description": hotspot.description, "geom": geojson})
        db.commit()
        new_id = result.fetchone()[0]
        logger.info(f"핫스팟 등록 - id={new_id}, name={hotspot.name}")
        return {
            "id": new_id,
            "name": hotspot.name,
            "description": hotspot.description,
            "coordinates": hotspot.coordinates
        }
    except Exception as e:
        logger.error(f"핫스팟 등록 실패 - {e}")
        raise


# 수정 (이름, 설명만)
@app.put("/api/hotspots/{hotspot_id}")
def update_hotspot(hotspot_id: int, hotspot: HotspotUpdate, db: Session = Depends(get_db)):
    try:
        db.execute(text(
            "UPDATE hotspots SET name=:name, description=:description WHERE id=:id"
        ), {"name": hotspot.name, "description": hotspot.description, "id": hotspot_id})
        db.commit()
        logger.info(f"핫스팟 수정 - id={hotspot_id}, name={hotspot.name}")
        return {"message": "updated"}
    except Exception as e:
        logger.error(f"핫스팟 수정 실패 - id={hotspot_id}, {e}")
        raise


# 삭제
@app.delete("/api/hotspots/{hotspot_id}")
def delete_hotspot(hotspot_id: int, db: Session = Depends(get_db)):
    try:
        db.execute(text("DELETE FROM hotspots WHERE id=:id"), {"id": hotspot_id})
        db.commit()
        logger.info(f"핫스팟 삭제 - id={hotspot_id}")
        return {"message": "deleted"}
    except Exception as e:
        logger.error(f"핫스팟 삭제 실패 - id={hotspot_id}, {e}")
        raise
