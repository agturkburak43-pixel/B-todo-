# YouTube Transkript Paneli

YouTube video linkini yapıştır, transkripti al. Zaman damgalı görüntüleme, kopyalama ve `.txt` indirme var.

Yalnızca Python standart kütüphanesi ve `youtube-transcript-api` kullanır. Bilgisayarda da Android tablette de çalışır.

## Android tablette (bilgisayar gerekmez)

Uygulama tabletin içinde çalışır. Tablet kendi internetini kullandığı için YouTube engellemez.

### Bir kerelik kurulum

1. **F-Droid**'den **Termux** uygulamasını kur: https://f-droid.org/packages/com.termux/
   Play Store'daki Termux eskidir, onu kullanma.
2. Aynı yerden **Termux:Widget**'ı da kur (ana ekran kısayolu için): https://f-droid.org/packages/com.termux.widget/
3. Termux'u aç ve şu satırı yapıştırıp Enter'a bas:
   ```bash
   curl -fsSL https://raw.githubusercontent.com/agturkburak43-pixel/B-todo-/claude/sleepy-ride-zsyx1c/termux/kur.sh | bash
   ```
   Soru sorarsa Enter'a bas. Birkaç dakika sürer.
4. Ana ekranda boş bir yere basılı tut → Widget'lar → **Termux:Widget** → listeden **Transkript**'i seç.

### Kullanım

- Ana ekrandaki **Transkript** kısayoluna dokun. Sunucu başlar ve panel tarayıcıda açılır.
- Termux'ta `transkript` yazmak da aynı işi yapar.
- Her başlatmada uygulama kendini GitHub'dan günceller.
- Kapatmak için: bildirim çubuğundaki Termux bildiriminde **Exit**'e bas.

## Bilgisayarda

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Tarayıcıda aç: http://127.0.0.1:8000

Tabletten aynı Wi-Fi ile bağlanmak için `python app.py --lan` çalıştır ve terminalde yazan `Ağdan:` adresini aç. `--lan` sunucuyu yerel ağdaki tüm cihazlara açar; yalnızca ev veya güvendiğin ağlarda kullan.

## Notlar

- Desteklenen link biçimleri: `watch?v=`, `youtu.be/`, `shorts/`, `embed/`, `live/` veya çıplak 11 karakterlik video ID.
- Dil seçilmezse önce Türkçe, sonra İngilizce, yoksa mevcut ilk altyazı kullanılır.
- Seçilen dilde altyazı yoksa ve çevrilebiliyorsa YouTube'un otomatik çevirisi kullanılır.
- Yalnızca altyazısı (elle veya otomatik) olan videolarda çalışır.
- YouTube, bulut sunucu IP'lerini engeller (`RequestBlocked` / `IpBlocked`). Bu yüzden uygulama bulutta değil, kendi cihazında çalışır.

## API

`POST /api/transcript` — gövde: `{"url": "...", "language": "tr"}`
