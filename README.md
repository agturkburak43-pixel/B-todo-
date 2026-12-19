# YouTube Transkript Paneli

YouTube video linkini yapıştır, transkripti al. Zaman damgalı görüntüleme, kopyalama ve `.txt` indirme var.

## Kurulum

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload
```

Tarayıcıda aç: http://127.0.0.1:8000

## Notlar

- Desteklenen link biçimleri: `watch?v=`, `youtu.be/`, `shorts/`, `embed/`, `live/` veya çıplak 11 karakterlik video ID.
- Dil seçilmezse önce Türkçe, sonra İngilizce, yoksa mevcut ilk altyazı kullanılır.
- Seçilen dilde altyazı yoksa ve çevrilebiliyorsa YouTube'un otomatik çevirisi kullanılır.
- Yalnızca altyazısı (elle veya otomatik) olan videolarda çalışır.
- YouTube, bulut sunucu IP'lerini sık engeller (`RequestBlocked` / `IpBlocked`). Kendi bilgisayarında çalıştırmak en sorunsuz yol.

## API

`POST /api/transcript` — gövde: `{"url": "...", "language": "tr"}`
