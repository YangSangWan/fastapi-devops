# 베이스 이미지: 용량이 작은 slim 버전 사용
FROM python:3.10-slim

# 컨테이너 안에서 작업할 기본 디렉토리 설정
WORKDIR /app

# 의존성 파일만 먼저 복사 (캐시 활용을 위해 코드보다 먼저)
COPY requirements.txt .

# 패키지 설치
RUN pip install -r requirements.txt

# Health Check용 curl 설치
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

# 나머지 소스코드 전체 복사
COPY . .

# 30초마다 /health 체크, 5초 안에 응답 없으면 비정상으로 판단
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# 컨테이너 시작 시 실행할 명령어 (0.0.0.0 으로 해야 외부에서 접근 가능)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]