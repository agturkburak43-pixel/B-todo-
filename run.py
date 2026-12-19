"""Sunucuyu yerel ağa açar; tablet aynı Wi-Fi'dan bağlanır."""
import socket

import uvicorn

PORT = 8000


def lan_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))  # paket gönderilmez, yalnızca arayüz seçilir
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


if __name__ == "__main__":
    print(f"\n  Bilgisayarda: http://127.0.0.1:{PORT}")
    print(f"  Tablette:     http://{lan_ip()}:{PORT}  (aynı Wi-Fi ağında)\n")
    uvicorn.run("app:app", host="0.0.0.0", port=PORT)
