from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse, Response
from starlette.routing import Route
import edge_tts


async def health(request):
    return JSONResponse({"status": "ok", "engine": "edge-tts"})


async def synthesize(request):
    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"detail": "Invalid JSON"}, status_code=400)

    text = str(data.get("text", "")).strip()
    if not text:
        return JSONResponse({"detail": "Empty text"}, status_code=400)

    voice = str(data.get("voice", "fr-FR-HenriNeural"))
    rate = str(data.get("rate", "+0%"))
    pitch = str(data.get("pitch", "+0Hz"))

    try:
        communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
        audio = bytearray()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio.extend(chunk["data"])
    except Exception as e:
        return JSONResponse({"detail": f"TTS error: {e}"}, status_code=500)

    if not audio:
        return JSONResponse({"detail": "No audio generated"}, status_code=500)

    return Response(content=bytes(audio), media_type="audio/mpeg")


app = Starlette(
    routes=[
        Route("/", health, methods=["GET", "HEAD"]),
        Route("/health", health, methods=["GET", "HEAD"]),
        Route("/tts", synthesize, methods=["POST"]),
    ],
    middleware=[
        Middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_methods=["*"],
            allow_headers=["*"],
        )
    ],
)
