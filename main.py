from fastapi import FastAPI, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session

app = FastAPI()

# static 폴더 마운트
app.mount("/static", StaticFiles(directory="static"), name="static")

# DB 연결 설정
DATABASE_URL = "postgresql://devuser:devpassword@localhost:5432/devdb"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

# DB 세션 의존성
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def read_root():
    return FileResponse("static/index.html")


@app.get("/health")
def health_check():
    return {"status": "ok"}


# DB 연결 확인 엔드포인트
@app.get("/db-check")
def db_check(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT PostGIS_Version()")).fetchone()
    return {"postgis_version": result[0]}
