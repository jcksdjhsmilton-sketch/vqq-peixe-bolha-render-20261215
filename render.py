#!/usr/bin/env python3
"""Runner portátil do notebook: mantém roteiro/cenas e troca apenas o ambiente Colab por paths locais."""
import hashlib, importlib, json, os, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)
FPS = 25
SAMPLES = 20
BLENDER = os.environ.get("BLENDER", "blender")
MP3 = Path(os.environ.get("VOICE_FILE", ROOT / "input" / "voz_bolha.mp3"))
if not MP3.exists():
    raise SystemExit(f"Áudio ausente: {MP3}. Coloque o MP3 da narração em input/voz_bolha.mp3 e rode novamente.")

sys.path.insert(0, str(ROOT))
import sync, hud
importlib.reload(sync); importlib.reload(hud)
WAV = OUT / "voz_cortada.wav"
filtro = ("silenceremove=start_periods=1:start_threshold=-42dB:stop_periods=-1:"
          "stop_duration=0.15:stop_threshold=-42dB:stop_silence=0.09")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(MP3), "-af", filtro, "-ar", "48000", str(WAV)], check=True)
DUR = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(WAV)]))
marca = hashlib.md5(WAV.read_bytes() + (ROOT / "roteiro.py").read_bytes()).hexdigest()
TLJ = OUT / "timeline.json"
tl = json.loads(TLJ.read_text()) if TLJ.exists() else {}
if tl.get("marca") != marca:
    from faster_whisper import WhisperModel
    import numpy as np
    pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(WAV), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"])
    audio = np.frombuffer(pcm, np.float32).copy()
    seg, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(audio, language="pt", word_timestamps=True)
    rec = [(w.word, w.start, w.end) for s in seg for w in s.words]
    linhas, ok = sync.alinhar(rec, DUR)
    print(f"Texto reconhecido: {ok:.0%}" + (" (divisão aproximada)" if ok < .6 else ""), flush=True)
    tl = sync.timeline(linhas, DUR, FPS, SAMPLES); tl["marca"] = marca
    TLJ.write_text(json.dumps(tl, ensure_ascii=False), encoding="utf-8")
chave = json.dumps([[c["id"], c["f0"], c["f1"]] for c in tl["cenas"]]) + str((FPS, SAMPLES)) + (ROOT / "cena.py").read_text()
QUADROS = OUT / f"render_{hashlib.md5(chave.encode()).hexdigest()[:8]}"
QUADROS.mkdir(exist_ok=True)

def blender(saida, modo):
    cmd = [BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(ROOT / "cena.py"), "--", str(TLJ), str(saida), modo]
    env = os.environ.copy(); env.setdefault("BLENDER_CPU", "1")
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
    tail=[]; n=0
    for line in p.stdout:
        tail=(tail+[line])[-40:]
        if line.startswith("Saved:"):
            n += 1
            if n % 25 == 0: print(n, "quadros", flush=True)
        if line.startswith(("CENA", "SEM GPU", "ERROR")): print(line.rstrip(), flush=True)
    if p.wait() != 0:
        print("".join(tail), file=sys.stderr)
        raise RuntimeError("Blender parou")

PV = OUT / "preview"; shutil.rmtree(PV, ignore_errors=True); PV.mkdir()
blender(PV, "preview")
from PIL import Image
grade = Image.new("RGB", (360*4, 640*5))
for n,c in enumerate(tl["cenas"]):
    im = Image.open(PV / f'p_{n:02d}_{c["id"]}.png').convert("RGBA").resize((1080,1920))
    im.alpha_composite(hud.overlay((c["f0"]+c["f1"])//2/FPS, tl))
    grade.paste(im.convert("RGB").resize((360,640)), ((n%4)*360, (n//4)*640))
grade.save(OUT / "preview.jpg")
if os.environ.get("PREVIEW_ONLY", "0") == "1":
    print(OUT / "preview.jpg", flush=True)
    raise SystemExit(0)
blender(QUADROS, "final")
import sfx; importlib.reload(sfx)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(WAV), "-af", "loudnorm=I=-14:TP=-1.5", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(OUT / "voz_norm.wav")], check=True)
sfx.misturar(str(OUT / "voz_norm.wav"), str(OUT / "mix.wav"), tl, 1.0)
TOTAL = tl["cenas"][-1]["f1"]
missing = [f for f in range(TOTAL) if not (QUADROS / f"q{f:05d}.png").exists()]
if missing: raise RuntimeError(f"Faltam {len(missing)} quadros")
FINAL = OUT / "vqq_peixe_bolha.mp4"
ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-i", str(OUT / "mix.wav"), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", str(FINAL)], stdin=subprocess.PIPE)
for f in range(TOTAL):
    im = Image.open(QUADROS / f"q{f:05d}.png").convert("RGBA").resize((1080,1920), Image.Resampling.LANCZOS)
    im.alpha_composite(hud.overlay(f/FPS, tl))
    ff.stdin.write(im.convert("RGB").tobytes())
ff.stdin.close()
if ff.wait() != 0: raise RuntimeError("FFmpeg parou")
print(FINAL, flush=True)
