"""신청 페이지 인트로(약 36초)의 배경음악을 ElevenLabs로 만들고, 소리들을 페이지에 넣을 sound.html 로 묶습니다.

키:   저장소 맨 위 .env 의 ELEVENLABS_API_KEY (저장소에 올리지 않습니다)
사용:
  python make_audio.py          # audio/music.mp3 가 없으면 만들고, signup/sound.html 다시 묶기
  python make_audio.py music    # 배경음악만 다시 만들기
효과음(whoosh, pop, typing, success, tidy, sting)은 원래 과정 research/video-04/audio 에서 가져왔습니다.
Apps Script 페이지는 따로 파일을 올릴 곳이 없어서, 소리를 작게 줄여 base64 로 sound.html 에 넣습니다.
"""
import base64, subprocess, sys
from pathlib import Path
import requests

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
AUDIO = HERE / "audio"
OUT = ROOT / "signup" / "sound.html"
API = "https://api.elevenlabs.io/v1"
SFX = ["whoosh", "pop", "typing", "success", "tidy", "sting"]
MUSIC_PROMPT = ("Bright, warm and friendly tech intro background music for a teacher training announcement, "
                "gentle plucked synths, soft marimba, light claps, warm pads, steady 108 bpm, optimistic, "
                "builds slightly toward the end, no vocals, clean ending")
MUSIC_MS = 37000


def key():
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("ELEVENLABS_API_KEY"):
            return line.split("=", 1)[1].strip().strip('"')
    raise SystemExit(".env 에 ELEVENLABS_API_KEY 가 없습니다")


def make_music():
    h = {"xi-api-key": key(), "Content-Type": "application/json"}
    r = requests.post(f"{API}/music", headers=h, timeout=300,
                      json={"prompt": MUSIC_PROMPT, "music_length_ms": MUSIC_MS, "force_instrumental": True})
    if r.status_code != 200:
        raise SystemExit(f"음악 생성 실패 {r.status_code} {r.text[:300]}")
    (AUDIO / "music.mp3").write_bytes(r.content)
    print("music:", len(r.content), "bytes")


def small(name, kbps):
    """mono 로 줄인 mp3 바이트"""
    src = AUDIO / f"{name}.mp3"
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-ac", "1", "-ar", "32000", "-b:a", f"{kbps}k",
                          "-f", "mp3", "pipe:1"], capture_output=True, check=True).stdout
    return "data:audio/mpeg;base64," + base64.b64encode(out).decode()


def bundle():
    parts = [f'  music: "{small("music", 48)}"']
    parts += [f'  {n}: "{small(n, 40)}"' for n in SFX]
    OUT.write_text("<script>\n/* 인트로 소리 (research/intro/make_audio.py 로 만듦) */\nwindow.INTRO_SOUND = {\n"
                   + ",\n".join(parts) + "\n};\n</script>\n", encoding="utf-8")
    print("sound.html:", OUT.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    if (len(sys.argv) > 1 and sys.argv[1] == "music") or not (AUDIO / "music.mp3").exists():
        make_music()
    bundle()
