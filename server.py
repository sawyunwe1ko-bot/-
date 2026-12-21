import os, uuid, shutil, subprocess, sys
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

BASE = Path(__file__).resolve().parent
WORK = BASE / "work"
WORK.mkdir(exist_ok=True)

app = FastAPI(title="ZEROX KARAOKE")
app.mount("/static", StaticFiles(directory=BASE / "public"), name="static")

@app.get("/", response_class=HTMLResponse)
def home():
    return (BASE / "public" / "index.html").read_text(encoding="utf-8")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/separate")
async def separate(file: UploadFile = File(...)):
    allowed = {".mp3", ".wav", ".flac", ".m4a", ".ogg"}
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in allowed:
        raise HTTPException(400, "MP3, WAV, FLAC, M4A သို့မဟုတ် OGG ဖိုင်ကိုသာတင်ပါ။")

    job = uuid.uuid4().hex
    job_dir = WORK / job
    input_dir = job_dir / "input"
    output_dir = job_dir / "output"
    input_dir.mkdir(parents=True)
    output_dir.mkdir()

    source = input_dir / ("song" + suffix)
    try:
        size = 0
        with source.open("wb") as out:
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                size += len(chunk)
                if size > 100 * 1024 * 1024:
                    raise HTTPException(413, "ဖိုင်အရွယ်အစား 100MB ထက်မကျော်ရပါ။")
                out.write(chunk)

        cmd = [
            sys.executable, "-m", "demucs.separate",
            "--two-stems", "vocals",
            "-n", "htdemucs",
            "--mp3", "--mp3-bitrate", "320",
            "-o", str(output_dir),
            str(source)
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
        if result.returncode != 0:
            detail = (result.stderr or result.stdout or "Demucs failed")[-5000:]
            raise HTTPException(500, "အသံခွဲမရပါ။ Server log: " + detail)

        candidates = list(output_dir.rglob("no_vocals.mp3"))
        vocal_candidates = list(output_dir.rglob("vocals.mp3"))
        if not candidates:
            raise HTTPException(500, "Instrumental ဖိုင်မတွေ့ပါ။")
        instrumental = job_dir / "instrumental.mp3"
        shutil.copy2(candidates[0], instrumental)
        vocals = None
        if vocal_candidates:
            vocals = job_dir / "vocals.mp3"
            shutil.copy2(vocal_candidates[0], vocals)

        return {
            "ok": True,
            "instrumental": f"/api/download/{job}/instrumental",
            "vocals": f"/api/download/{job}/vocals" if vocals else None
        }
    except subprocess.TimeoutExpired:
        raise HTTPException(504, "သီချင်းခွဲချိန် 30 မိနစ်ကျော်သွားပါတယ်။")
    finally:
        await file.close()

@app.get("/api/download/{job}/{kind}")
def download(job: str, kind: str):
    if kind not in {"instrumental", "vocals"} or "/" in job or ".." in job:
        raise HTTPException(404, "မတွေ့ပါ။")
    path = WORK / job / f"{kind}.mp3"
    if not path.exists():
        raise HTTPException(404, "ဖိုင်မတွေ့ပါ။")
    return FileResponse(path, media_type="audio/mpeg", filename=f"ZEROX_{kind}.mp3")
