import os
import psycopg
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

DATABASE_URL = os.environ["DATABASE_URL"]

# Dominios permitidos a llamar esta API (tu frontend)
ALLOWED_ORIGINS = [
    "https://www.nicolascarreras.com.ar",
    "https://nicolascarreras.com.ar",
]


def get_conn():
    return psycopg.connect(DATABASE_URL)


def init_db():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "CREATE TABLE IF NOT EXISTS visitas (id INT PRIMARY KEY, total BIGINT NOT NULL)"
            )
            cur.execute(
                "INSERT INTO visitas (id, total) VALUES (1, 0) ON CONFLICT (id) DO NOTHING"
            )
        conn.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.post("/visita")
def sumar_visita():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE visitas SET total = total + 1 WHERE id = 1 RETURNING total"
            )
            total = cur.fetchone()[0]
        conn.commit()
    return {"total": total}


@app.get("/total")
def obtener_total():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT total FROM visitas WHERE id = 1")
            row = cur.fetchone()
            total = row[0] if row else 0
    return {"total": total}


@app.get("/")
def health():
    return {"status": "ok"}
