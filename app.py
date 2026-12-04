from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel
import edge_tts

app = FastAPI(title="Motion Studio Cloud VO Bridge")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class TTSRequest(BaseModel):
    text: str
    voice: str = "fr-FR-HenriNeural"
    rate: str = "+0%"
    pitch: str = "+0Hz"

@app.get("/")
@app.get("/health")
async def health():
    return {"status": "ok", "engine": "edge-tts"}

@app.post("/tts")
async def synthesize(req: TTSRequest):
    text = req.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Empty text")
    communicate = edge_tts.Communicate(
        text, req.voice, rate=req.rate, pitch=req.pitch
    )
    audio = bytearray()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio.extend(chunk["data"])
    if not audio:
        raise HTTPException(status_code=500, detail="No audio generated")
    return Response(content=bytes(audio), media_type="audio/mpeg")
