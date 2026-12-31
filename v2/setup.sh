#!/usr/bin/env bash
# v2 렌더 준비: 글꼴(Noto Sans KR 가변, OFL) · Playwright · ffmpeg. 이미 있으면 건너뛴다.
set -e
if ! fc-list | grep -qi 'NotoSansKR'; then
  mkdir -p "$HOME/.fonts"
  curl -fsSL --retry 2 -o "$HOME/.fonts/NotoSansKR.ttf" 'https://raw.githubusercontent.com/google/fonts/main/ofl/notosanskr/NotoSansKR%5Bwght%5D.ttf'
  fc-cache -f "$HOME/.fonts"
fi
fc-list | grep -i 'NotoSansKR' | head -2
python3 -c 'import playwright, PIL' 2>/dev/null || pip install -q playwright pillow
python3 -c 'from playwright.sync_api import sync_playwright as s; p=s().start(); p.chromium.launch().close(); p.stop()' 2>/dev/null || python3 -m playwright install --with-deps chromium
command -v ffmpeg >/dev/null || { sudo apt-get update -qq && sudo apt-get install -y -qq ffmpeg; }
ffmpeg -version | head -1
echo READY
