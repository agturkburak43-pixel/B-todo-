#!/data/data/com.termux/files/usr/bin/bash
# Android tablette (Termux) YouTube Transkript kurulumu.
# Kullanım (Termux içinde):
#   curl -fsSL https://raw.githubusercontent.com/agturkburak43-pixel/B-todo-/claude/sleepy-ride-zsyx1c/termux/kur.sh | bash
set -e

REPO="https://github.com/agturkburak43-pixel/B-todo-.git"
BRANCH="claude/sleepy-ride-zsyx1c"
DIR="$HOME/transkript"

echo ">> Paketler kuruluyor..."
pkg update -y
pkg install -y python git

if [ -d "$DIR/.git" ]; then
  echo ">> Güncelleniyor..."
  git -C "$DIR" pull --ff-only
else
  echo ">> İndiriliyor..."
  git clone --depth 1 --branch "$BRANCH" "$REPO" "$DIR"
fi

echo ">> Python paketi kuruluyor..."
pip install --upgrade -r "$DIR/requirements.txt"

# Başlatma betiği: sunucu zaten çalışıyorsa yalnızca tarayıcıyı açar.
mkdir -p "$HOME/.shortcuts"
cat > "$HOME/.shortcuts/Transkript" <<'SH'
#!/data/data/com.termux/files/usr/bin/bash
if ! curl -s -o /dev/null http://127.0.0.1:8000/; then
  cd "$HOME/transkript"
  git pull --ff-only -q 2>/dev/null || true
  nohup python app.py > "$HOME/transkript.log" 2>&1 &
  for _ in $(seq 1 20); do
    curl -s -o /dev/null http://127.0.0.1:8000/ && break
    sleep 0.5
  done
fi
termux-open-url http://127.0.0.1:8000/
SH
chmod +x "$HOME/.shortcuts/Transkript"
ln -sf "$HOME/.shortcuts/Transkript" "$PREFIX/bin/transkript"

echo
echo "Kurulum tamam."
echo "Başlatmak için Termux'ta yaz:  transkript"
echo "Ana ekrandan tek dokunuş için: Termux:Widget ekle, listeden 'Transkript'i seç."
