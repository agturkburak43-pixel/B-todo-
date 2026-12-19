"""YouTube transkript paneli: link al, transkripti döndür."""
import re

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from youtube_transcript_api import (
    IpBlocked,
    NoTranscriptFound,
    RequestBlocked,
    TranscriptsDisabled,
    VideoUnavailable,
    YouTubeTranscriptApi,
    YouTubeTranscriptApiException,
)

app = FastAPI(title="YouTube Transkript")
app.mount("/static", StaticFiles(directory="static"), name="static")

ID_PATTERNS = [
    r"(?:v=|/v/|youtu\.be/|/embed/|/shorts/|/live/)([A-Za-z0-9_-]{11})",
    r"^([A-Za-z0-9_-]{11})$",
]


def extract_video_id(url: str) -> str | None:
    url = url.strip()
    for pattern in ID_PATTERNS:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


class TranscriptRequest(BaseModel):
    url: str
    language: str | None = None  # örn. "tr", "en"; boşsa uygun olanı seç


@app.get("/")
def index():
    return FileResponse("static/index.html")


@app.post("/api/transcript")
def get_transcript(req: TranscriptRequest):
    video_id = extract_video_id(req.url)
    if not video_id:
        raise HTTPException(400, "Geçerli bir YouTube linki değil.")

    api = YouTubeTranscriptApi()
    try:
        transcripts = api.list(video_id)
        preferred = [req.language] if req.language else []
        preferred += ["tr", "en"]
        try:
            transcript = transcripts.find_transcript(preferred)
        except NoTranscriptFound:
            transcript = next(iter(transcripts))
            if req.language and transcript.is_translatable:
                transcript = transcript.translate(req.language)
        fetched = transcript.fetch()
    except TranscriptsDisabled:
        raise HTTPException(404, "Bu videoda altyazı kapalı.")
    except VideoUnavailable:
        raise HTTPException(404, "Video bulunamadı veya erişilemiyor.")
    except (NoTranscriptFound, StopIteration):
        raise HTTPException(404, "Bu video için transkript yok.")
    except (RequestBlocked, IpBlocked):
        raise HTTPException(
            503,
            "YouTube bu sunucunun IP adresini engelledi. "
            "Uygulamayı kendi bilgisayarında çalıştır veya proxy kullan.",
        )
    except YouTubeTranscriptApiException as exc:
        raise HTTPException(502, f"YouTube hatası: {type(exc).__name__}")
    except Exception as exc:  # ağ hataları vb.
        raise HTTPException(502, f"YouTube'a bağlanılamadı: {type(exc).__name__}")

    segments = [
        {"start": s.start, "duration": s.duration, "text": s.text}
        for s in fetched.snippets
    ]
    return {
        "video_id": video_id,
        "language": transcript.language,
        "language_code": transcript.language_code,
        "is_generated": transcript.is_generated,
        "segments": segments,
        "text": " ".join(s["text"] for s in segments),
    }
