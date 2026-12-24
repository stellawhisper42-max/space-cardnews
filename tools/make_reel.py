#!/usr/bin/env python3
"""카드 폴더(01.jpg…)를 인스타 릴스용 세로 영상 reel.mp4 로 만든다.
사용: python3 tools/make_reel.py cards/<폴더> [초/장=3.0]
- 1080×1920(9:16), 30fps, H.264 + 무음 AAC(업로드 호환용)
- 카드(4:5)는 90%로 줄여 위쪽에 배치 → 아래 릴스 UI(캡션·버튼)에 서명·크레딧이 가리지 않음
- 배경은 같은 카드를 흐리고 어둡게 채움, 장 사이 0.4초 페이드
- 표지(01)는 2.5초 + 빠르게 시작해 느려지는 확대(1.00→1.15, ease-out: 0.5초 안에 약 절반)
  (2026-12-03: 11/30 릴스 넘김률 88.8%·평균 시청 2.7초 → 정지 화면 3.5초 표지를 단축·모션 추가)
  (2026-12-24: 6% 등속 확대는 눈에 거의 안 띔 — 릴스 9개 넘김률 52~94% → 확대 폭 15%·초반 가속)
- 릴스 표지 이미지는 cover.jpg(1080×1920)로 함께 저장
"""
import subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageFilter, ImageEnhance

W, H = 1080, 1920
SCALE = 0.9
TOP = 250          # 위 여백(상단 UI 피함)
FADE = 0.4
COVER = 2.5       # 표지 노출 초
ZOOM = 0.15       # 표지 확대 비율 (ease-out)
FPS = 30


def frame(card_path, out_path):
    card = Image.open(card_path).convert("RGB")
    bg = card.resize((W, int(card.height * W / card.width * 1.45)))
    bg = bg.crop((0, (bg.height - H) // 2, W, (bg.height - H) // 2 + H))
    bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(40))).enhance(0.35)
    cw, ch = int(card.width * SCALE), int(card.height * SCALE)
    bg.paste(card.resize((cw, ch), Image.LANCZOS), ((W - cw) // 2, TOP))
    bg.save(out_path, "JPEG", quality=94)


def main(folder, per=3.0):
    d = Path(folder)
    cards = sorted(p for p in d.glob("[0-9][0-9].jpg"))
    if not cards:
        sys.exit(f"no cards in {d}")
    tmp = Path(tempfile.mkdtemp())
    frames = []
    for c in cards:
        f = tmp / c.name
        frame(c, f)
        frames.append(f)
    frame(cards[0], d / "cover.jpg")
    durs = [COVER] + [per] * (len(frames) - 1)
    args = []
    for f, t in zip(frames, durs):
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{t + FADE:.2f}", "-i", str(f)]
    n = len(frames)
    args += ["-f", "lavfi", "-t", f"{sum(durs) + FADE:.2f}", "-i", "anullsrc=r=44100:cl=stereo"]
    nz = int((COVER + FADE) * FPS)
    chain = [f"[0:v]scale={W*2}:{H*2},zoompan=z='1+{ZOOM}*(1-pow(1-min(on/{nz}\\,1)\\,3))':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
             f":d=1:s={W}x{H}:fps={FPS},setsar=1[z0]"]
    for i in range(1, n):
        chain.append(f"[{i}:v]fps={FPS},setsar=1[s{i}]")
    prev, off = "[z0]", 0.0
    for i in range(1, n):
        off += durs[i - 1]
        out = f"[v{i}]"
        chain.append(f"{prev}[s{i}]xfade=transition=fade:duration={FADE}:offset={off:.2f}{out}")
        prev = out
    chain.append(f"{prev}format=yuv420p,fps=30[vout]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *args, "-filter_complex", ";".join(chain),
           "-map", "[vout]", "-map", f"{n}:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
           "-c:a", "aac", "-b:a", "96k", "-shortest", "-movflags", "+faststart", str(d / "reel.mp4")]
    subprocess.run(cmd, check=True)
    print(d / "reel.mp4")


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 3.0)
