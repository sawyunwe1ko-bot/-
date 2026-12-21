import os, uuid, shutil, subprocess, sys
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

BASE=Path(__file__).parent
WORK=BASE/"work"
WORK.mkdir(exist_ok=True)
app=FastAPI(title="ZERØX KARAOKE AI")

@app.get("/api/health")
def health():
    return {"ready": True, "engine": "Demucs htdemucs"}

@app.post("/api/separate")
async def separate(file: UploadFile=File(...)):
    allowed={".mp3",".wav",".m4a",".flac",".ogg",".aac"}
    ext=Path(file.filename or "").suffix.lower()
    if ext not in allowed:
        raise HTTPException(400,"MP3, WAV, M4A, FLAC, OGG သို့မဟုတ် AAC ဖိုင်သာ အသုံးပြုပါ။")
    job=uuid.uuid4().hex
    jobdir=WORK/job
    jobdir.mkdir()
    src=jobdir/("input"+ext)
    try:
        with src.open("wb") as out:
            shutil.copyfileobj(file.file,out)
        cmd=[sys.executable,"-m","demucs","--two-stems=vocals","-n","htdemucs","-o",str(jobdir),str(src)]
        proc=subprocess.run(cmd,capture_output=True,text=True,timeout=3600)
        if proc.returncode:
            raise HTTPException(500,"Demucs AI error: "+(proc.stderr[-1200:] or proc.stdout[-1200:]))
        candidates=list(jobdir.rglob("no_vocals.wav"))
        vocals=list(jobdir.rglob("vocals.wav"))
        if not candidates or not vocals:
            raise HTTPException(500,"AI output files မတွေ့ပါ။")
        # Keep the result files in a stable folder for download.
        outdir=WORK/job/"result"
        outdir.mkdir(exist_ok=True)
        shutil.copy2(candidates[0],outdir/"instrumental.wav")
        shutil.copy2(vocals[0],outdir/"vocals.wav")
        return {"instrumental_url":f"/api/file/{job}/instrumental","vocals_url":f"/api/file/{job}/vocals"}
    except subprocess.TimeoutExpired:
        raise HTTPException(504,"AI processing အချိန်ကျော်သွားပါသည်။")
    finally:
        try: src.unlink(missing_ok=True)
        except: pass

@app.get("/api/file/{job}/{kind}")
def get_file(job:str,kind:str):
    if kind not in {"instrumental","vocals"} or not job.isalnum():
        raise HTTPException(404,"Not found")
    path=WORK/job/"result"/(kind+".wav")
    if not path.exists(): raise HTTPException(404,"File not found")
    return FileResponse(path,media_type="audio/wav",filename=f"zerox-{kind}.wav")

app.mount("/",StaticFiles(directory=BASE/"public",html=True),name="public")
