#!/usr/bin/env python3
"""카드뉴스 스튜디오 v2: spec.v2.json 하나로 릴스 영상 + 4:5 카드를 만든다.

사용
  python3 v2/make_post.py requests cards/<폴더>/spec.v2.json   # 없는 사진을 assets/requests.txt·licenses.csv에 추가
  python3 v2/make_post.py stills   cards/<폴더>/spec.v2.json   # 01.jpg…(1080×1350) + cover.jpg(1080×1920) + sheet.jpg(검수용)
  python3 v2/make_post.py reel     cards/<폴더>/spec.v2.json   # 위 + reel.mp4(1080×1920, 30fps, 소리 포함)
"""
import base64, csv, json, subprocess, sys, tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FPS = 30


def requests_(spec):
    """사진이 저장소에 없으면 자동 다운로드 목록에 넣고, 라이선스를 기록한다."""
    req, lic = ROOT / "assets/requests.txt", ROOT / "assets/licenses.csv"
    have = req.read_text(encoding="utf-8") if req.exists() else ""
    rows = lic.read_text(encoding="utf-8") if lic.exists() else ""
    added = []
    for a in spec["assets"].values():
        name = Path(a["file"]).name
        if not (ROOT / a["file"]).exists() and f"{name}|" not in have:
            with req.open("a", encoding="utf-8") as f:
                f.write(("" if have.endswith("\n") or not have else "\n") + f"{name}|{a['url']}\n")
            have = req.read_text(encoding="utf-8")
            added.append(name)
        if name not in rows:
            with lic.open("a", encoding="utf-8", newline="") as f:
                if rows and not rows.endswith("\n"):
                    f.write("\n")
                csv.writer(f, lineterminator="\n").writerow([name, a["page"], a["credit"], a["license"], date.today().isoformat()])
            rows = lic.read_text(encoding="utf-8")
    print("추가 요청:", added or "없음")


def main(mode, spec_path):
    spec_path = Path(spec_path).resolve()
    out = spec_path.parent
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    if mode == "requests":
        return requests_(spec)

    from PIL import Image
    from playwright.sync_api import sync_playwright

    for name, a in spec["assets"].items():
        p = ROOT / a["file"]
        if not p.exists():
            sys.exit(f"사진 없음: {name} → {p} (먼저 requests 실행 후 push, 1~2분 뒤 git pull)")
        a["_src"] = p.as_uri()

    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto((ROOT / "v2/studio.html").as_uri())
        total = pg.evaluate("s => boot(s)", spec)

        for old in out.glob("[0-9][0-9].jpg"):
            old.unlink()
        times = pg.evaluate("stillTimes()")
        cards = []
        for i, t in enumerate(times, 1):
            pg.evaluate("t => seek(t)", t)
            f = out / f"{i:02d}.jpg"
            pg.screenshot(path=str(f), type="jpeg", quality=93, clip={"x": 0, "y": 240, "width": 1080, "height": 1350})
            cards.append(f)
            if i == 1:
                pg.screenshot(path=str(out / "cover.jpg"), type="jpeg", quality=93)
        # 검수용 모음(9:16 전체, 장면마다 1장)
        sheet = Image.new("RGB", (len(times) * 366, 640), "#444")
        with tempfile.TemporaryDirectory() as td:
            for i, t in enumerate(times):
                pg.evaluate("t => seek(t)", t)
                q = Path(td) / f"{i}.jpg"
                pg.screenshot(path=str(q), type="jpeg", quality=90)
                sheet.paste(Image.open(q).resize((360, 640)), (i * 366, 0))
        sheet.save(out / "sheet.jpg", quality=90)

        if mode == "reel":
            with tempfile.TemporaryDirectory() as td:
                wav = Path(td) / "a.wav"
                wav.write_bytes(base64.b64decode(pg.evaluate("audioWav()")))
                cmd = ["ffmpeg", "-y", "-loglevel", "error",
                       "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS), "-i", "-", "-i", str(wav),
                       "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", str(FPS),
                       "-vf", "scale=in_color_matrix=bt601:in_range=full:out_color_matrix=bt709:out_range=limited,format=yuv420p",
                       "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                       "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out / "reel.mp4")]
                ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
                n = int(round(total * FPS))
                for k in range(n):
                    pg.evaluate("t => seek(t)", k / FPS)
                    ff.stdin.write(pg.screenshot(type="jpeg", quality=95))
                ff.stdin.close()
                if ff.wait():
                    sys.exit("ffmpeg 실패")
            print(f"reel.mp4 {total:.1f}초, {n}프레임")
            # 색 검사: 영상 속 표지와 cover.jpg의 평균 색이 다르면(색 규격 오류) 멈춘다
            with tempfile.TemporaryDirectory() as td:
                fr = Path(td) / "f.png"
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{times[0]:.3f}", "-i", str(out / "reel.mp4"),
                                "-frames:v", "1", "-vf", "scale=in_color_matrix=bt709:out_range=full,format=rgb24", str(fr)], check=True)
                mean = lambda im: im.convert("RGB").resize((1, 1), Image.BOX).getpixel((0, 0))
                a, c = mean(Image.open(fr)), mean(Image.open(out / "cover.jpg"))
            gap = max(abs(x - y) for x, y in zip(a, c))
            print(f"색 검사: 영상 {a} / 표지 {c} / 차이 {gap}")
            if gap > 5:
                sys.exit("영상 색이 카드와 다름")
        b.close()
    print(f"카드 {len(cards)}장 → {out}")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("requests", "stills", "reel"):
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
