# Tally Matrix Controller
CONTEC PIO-1616B(PCI Express) 기반 탈리 램프 매트릭스 제어 시스템

## 구성
- **Backend**: FastAPI + WebSocket (Python)
- **Frontend**: React + Vite
- **Driver**: CONTEC Linux DIO Driver (libcaio.so)

---

## 1. CONTEC 드라이버 설치

```bash
# CONTEC 공식 사이트에서 Linux DIO 드라이버 다운로드
# https://www.contec.com → Support → Driver → Digital I/O → Linux → PIO-1616BL

tar xzf dio_linux_*.tar.gz
cd dio_linux_*
make && sudo make install

# 확인
ls /usr/lib/libcaio.so
```

---

## 2. 백엔드 실행

```bash
cd backend
pip install -r requirements.txt

# 개발 (Mock 모드 — 보드 없이 동작)
MOCK_DRIVER=true uvicorn main:app --reload --port 8000

# 실제 보드 사용
MOCK_DRIVER=false uvicorn main:app --host 0.0.0.0 --port 8000
```

---

## 3. 프론트엔드 실행

```bash
cd frontend
npm install
npm run dev        # 개발 서버 (http://localhost:5173)
npm run build      # 배포용 빌드 → dist/
```

---

## 4. 프로덕션 배포

```bash
# 프론트엔드 빌드
cd frontend && npm run build

# systemd 등록
sudo cp systemd/tally-matrix.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now tally-matrix
```

---

## 5. 환경 변수

| 변수 | 기본값 | 설명 |
|------|--------|------|
| `MOCK_DRIVER` | `true` | 하드웨어 없이 동작 (개발용) |
| `NUM_SOURCES` | `8` | 소스 채널 수 |
| `NUM_OUTPUTS` | `16` | 출력 채널 수 |

---

## 6. API 엔드포인트

| 메서드 | 경로 | 설명 |
|--------|------|------|
| `GET` | `/api/state` | 전체 상태 조회 |
| `POST` | `/api/route` | 소스→출력 라우팅 설정 |
| `POST` | `/api/activate` | 소스 활성화/비활성화 |
| `POST` | `/api/clear` | 전체 초기화 |
| `POST` | `/api/label` | 레이블 변경 |
| `WS` | `/ws` | 실시간 상태 브로드캐스트 |

---

## 7. 하드웨어 연결 참고

- PIO-1616B 출력은 **오픈 컬렉터** 방식
- 탈리 램프 전류가 정격 초과 시 **트랜지스터 버퍼** 필요
- 채널 번호는 **0-based** (CH0 ~ CH15)
# tallymatrix
