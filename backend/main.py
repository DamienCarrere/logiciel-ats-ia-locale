from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.config import FRONTEND_DIR, GENERATED_DIR
from backend.routers import analyze, compare, generate, job_fetch, tailor

app = FastAPI(title="Logiciel ATS")

app.include_router(analyze.router)
app.include_router(compare.router)
app.include_router(generate.router)
app.include_router(job_fetch.router)
app.include_router(tailor.router)

app.mount("/static", StaticFiles(directory=FRONTEND_DIR / "static"), name="static")
app.mount("/downloads", StaticFiles(directory=GENERATED_DIR), name="downloads")


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/")
def index():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/{page_name}.html")
def serve_page(page_name: str):
    page_path = FRONTEND_DIR / f"{page_name}.html"
    if page_path.exists():
        return FileResponse(page_path)
    return FileResponse(FRONTEND_DIR / "index.html")
