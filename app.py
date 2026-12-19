"""YouTube transkript paneli: link al, transkripti döndür.

Yalnızca Python standart kütüphanesi + youtube-transcript-api kullanır,
böylece bilgisayarda da Android tablette (Termux) de çalışır.

    python app.py          # yalnızca bu cihaz: http://127.0.0.1:8000
    python app.py --lan    # yerel ağdaki diğer cihazlar da bağlanabilir
"""
import argparse
import json
import mimetypes
import re
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from youtube_transcript_api import (
    IpBlocked,
    NoTranscriptFound,
    RequestBlocked,
    TranscriptsDisabled,
    VideoUnavailable,
    YouTubeTranscriptApi,
    YouTubeTranscriptApiException,
)

STATIC_DIR = Path(__file__).resolve().parent / "static"
PORT = 8000

ID_PATTERNS = [
    r"(?:v=|/v/|youtu\.be/|/embed/|/shorts/|/live/)([A-Za-z0-9_-]{11})",
    r"^([A-Za-z0-9_-]{11})$",
]


class ApiError(Exception):
    def __init__(self, status: int, detail: str):
        super().__init__(detail)
        self.status = status
        self.detail = detail


def extract_video_id(url: str) -> str | None:
    url = url.strip()
    for pattern in ID_PATTERNS:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def get_transcript(url: str, language: str | None = None) -> dict:
    video_id = extract_video_id(url)
    if not video_id:
        raise ApiError(400, "Geçerli bir YouTube linki değil.")

    api = YouTubeTranscriptApi()
    try:
        transcripts = api.list(video_id)
        preferred = [language] if language else []
        preferred += ["tr", "en"]
        try:
            transcript = transcripts.find_transcript(preferred)
        except NoTranscriptFound:
            transcript = next(iter(transcripts))
            if language and transcript.is_translatable:
                transcript = transcript.translate(language)
        fetched = transcript.fetch()
    except TranscriptsDisabled:
        raise ApiError(404, "Bu videoda altyazı kapalı.")
    except VideoUnavailable:
        raise ApiError(404, "Video bulunamadı veya erişilemiyor.")
    except (NoTranscriptFound, StopIteration):
        raise ApiError(404, "Bu video için transkript yok.")
    except (RequestBlocked, IpBlocked):
        raise ApiError(
            503,
            "YouTube bu cihazın IP adresini engelledi. "
            "Başka bir ağdan (ör. ev Wi-Fi'ı) dene.",
        )
    except YouTubeTranscriptApiException as exc:
        raise ApiError(502, f"YouTube hatası: {type(exc).__name__}")
    except Exception as exc:  # ağ hataları vb.
        raise ApiError(502, f"YouTube'a bağlanılamadı: {type(exc).__name__}")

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


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, body: bytes, content_type: str):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, data: dict):
        body = json.dumps(data, ensure_ascii=False).encode()
        self._send(status, body, "application/json; charset=utf-8")

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/":
            path = "/static/index.html"
        if not path.startswith("/static/"):
            return self._json(404, {"detail": "Bulunamadı"})
        file = (STATIC_DIR / path[len("/static/"):]).resolve()
        if not file.is_relative_to(STATIC_DIR) or not file.is_file():
            return self._json(404, {"detail": "Bulunamadı"})
        content_type = mimetypes.guess_type(file.name)[0] or "application/octet-stream"
        if content_type.startswith("text/") or file.suffix == ".json":
            content_type += "; charset=utf-8"
        self._send(200, file.read_bytes(), content_type)

    def do_POST(self):
        if self.path != "/api/transcript":
            return self._json(404, {"detail": "Bulunamadı"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            req = json.loads(self.rfile.read(length) or b"{}")
            url = req.get("url")
            if not isinstance(url, str):
                raise ApiError(400, "url alanı gerekli.")
            self._json(200, get_transcript(url, req.get("language") or None))
        except ApiError as err:
            self._json(err.status, {"detail": err.detail})
        except json.JSONDecodeError:
            self._json(400, {"detail": "Geçersiz istek."})


def lan_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))  # paket gönderilmez, yalnızca arayüz seçilir
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def main():
    parser = argparse.ArgumentParser(description="YouTube transkript paneli")
    parser.add_argument("--lan", action="store_true", help="yerel ağa aç")
    parser.add_argument("--port", type=int, default=PORT)
    args = parser.parse_args()

    host = "0.0.0.0" if args.lan else "127.0.0.1"
    server = ThreadingHTTPServer((host, args.port), Handler)
    print(f"\n  Bu cihazda:  http://127.0.0.1:{args.port}")
    if args.lan:
        print(f"  Ağdan:       http://{lan_ip()}:{args.port}  (aynı Wi-Fi ağında)")
    print("  Durdurmak için Ctrl+C\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
