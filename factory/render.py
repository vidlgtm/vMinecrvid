import os, json, re, ctypes as C, subprocess as sp, sys, hashlib, math, shutil
from pathlib import Path
from scene import Stage, np
from catalog import worlds, actions, cameras, voices, MAX_SHOT, MIN_SHOT
from contract import validate, resolve_cameras, words
import physics
import soundfile as sf


def encode(s, audio, rate, dest, lib, w, h, fps, seconds=0):
    ff = shutil.which("ffmpeg") or __import__("imageio_ffmpeg").get_ffmpeg_exe()
    need = len(audio) / rate + 0.32
    if need > MAX_SHOT + 1e-6:
        raise ValueError(f"Cut is {need:.2f}s; the limit is {MAX_SHOT}s (D10). Shorten the line.")
    n = math.ceil(max(MIN_SHOT, need, seconds) * fps - 1e-9)
    dur = n / fps
    assert dur <= MAX_SHOT + 1 / fps, "cut longer than the cap"
    padded = np.zeros(round(dur * rate), dtype="f")
    start = int(rate * 0.12)
    padded[start : start + len(audio)] = audio
    wav = dest.with_suffix(".wav")
    sf.write(wav, padded, rate)
    tmp = dest.with_suffix(".part.mp4")
    cmd = [
        ff,
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{w}x{h}",
        "-r",
        str(fps),
        "-i",
        "-",
        "-i",
        str(wav),
        "-pix_fmt",
        "yuv420p",
        "-c:v",
        "libx264",
        "-threads",
        "2",
        "-preset",
        "veryfast",
        "-crf",
        "17",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        "-movflags",
        "+faststart",
        str(tmp),
    ]
    stage = Stage(s)
    buf = np.empty((h, w, 3), dtype="uint8")
    ptr = C.c_void_p
    with sp.Popen(cmd, stdin=sp.PIPE) as p:
        try:
            for i in range(n):
                seg = padded[round(i * rate / fps) : round((i + 1) * rate / fps)]
                mouth = min(1, np.sqrt(np.mean(seg**2)) * 10)
                cam, data = stage.frame(i / fps, dur, mouth, w < h)
                physics.verify(stage.last, i / fps)
                assert (
                    data.shape[1] == 16 and cam.size == 22 and data.flags.c_contiguous
                )
                if lib.render(
                    w,
                    h,
                    ptr(cam.ctypes.data),
                    ptr(data.ctypes.data),
                    len(data),
                    ptr(buf.ctypes.data),
                ):
                    raise RuntimeError("CUDA render failed")
                p.stdin.write(buf)
        finally:
            p.stdin.close()
        if p.wait():
            raise RuntimeError("FFmpeg failed")
    tmp.replace(dest)
    wav.unlink()
    print(dest, n, "frames", flush=True)
    return n


def ffmpeg_exe():
    return shutil.which("ffmpeg") or __import__("imageio_ffmpeg").get_ffmpeg_exe()


def fit(a, sr, line):
    """Keep the cut under the 2.5 s cap: tempo-adjust slightly, otherwise ask for a shorter line."""
    cap = MAX_SHOT - 0.32 - 0.01
    d = len(a) / sr
    if d <= cap:
        return a
    tempo = d / cap
    if tempo > 1.35:
        raise ValueError(f"Spoken line is {d:.2f}s for '{line}'; shorten it (limit {cap:.2f}s of speech).")
    r = sp.run(
        [ffmpeg_exe(), "-loglevel", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-",
         "-filter:a", f"atempo={tempo:.4f}", "-f", "f32le", "-"],
        input=a.astype("<f4").tobytes(), capture_output=True, check=True,
    )
    return np.frombuffer(r.stdout, dtype="<f4").copy()


def assemble(parts, sr, fps, folder, dest):
    """parts: [(mp4, frames)]. Rebuild one continuous soundtrack (no AAC priming gaps)."""
    ff = ffmpeg_exe()
    with open(folder / "audio.pcm", "wb") as track:
        for part, frames in parts:
            size = 2 * round(frames * sr / fps)
            samples = sp.check_output([ff, "-loglevel", "error", "-i", str(part), "-f", "s16le", "-ac", "1", "-ar", str(sr), "-"])
            track.write(samples[:size].ljust(size, b"\0"))
    (folder / "list.txt").write_text("".join(f"file {p.name}\nduration {n / fps:.6f}\n" for p, n in parts))
    sp.run(
        [ff, "-loglevel", "error", "-y", "-f", "concat", "-safe", "1", "-i", str(folder / "list.txt"),
         "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", str(folder / "audio.pcm"),
         "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-movflags", "+faststart", str(dest)],
        check=True,
    )


def size_for(cfg):
    h = cfg["height"]
    w = h * 16 // 9
    w -= w % 2
    return (h, w) if cfg["orientation"] == "portrait" else (w, h)


def preview(argv):
    """CPU preview with a robot voice (espeak-ng). NOT the T4 render and NOT Chatterbox."""
    import argparse, tempfile

    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--orientation", default=None)
    ap.add_argument("--height", type=int, default=360)
    ap.add_argument("--fps", type=int, default=12)
    ap.add_argument("--lib", default=os.environ.get("PREVIEW_LIB", "/tmp/preview.so"))
    ap.add_argument("--limit", type=int, default=0, help="only the first N cuts (smoke test)")
    a = ap.parse_args(argv)
    cfg = json.load(open("settings.json"))
    cfg.update(height=a.height, fps=a.fps)
    if a.orientation:
        cfg["orientation"] = a.orientation
    story = json.load(open(a.preview))
    validate(story, cfg)
    scenes = resolve_cameras(story["scenes"])
    if a.limit:
        scenes = scenes[: a.limit]
    w, h = size_for(cfg)
    lib = C.CDLL(a.lib)
    out = Path(a.out)
    folder = Path(tempfile.mkdtemp())
    parts, sr = [], 22050
    for k, s in enumerate(scenes):
        wav = folder / f"s{k}.wav"
        speed = 165
        for _ in range(6):
            sp.run(["espeak-ng", "-v", "en-us", "-s", str(speed), "-w", str(wav), re.sub(r"\[(laugh|chuckle|cough)\]", "", s["line"])], check=True)
            audio, sr = sf.read(wav, dtype="float32")
            if len(audio) / sr <= MAX_SHOT - 0.33:
                break
            speed += 25
        audio = audio * (0.6 / max(1e-3, np.abs(audio).max()))
        dest = folder / f"c{k}.mp4"
        parts.append((dest, encode(s, audio, sr, dest, lib, w, h, cfg["fps"])))
    out.parent.mkdir(parents=True, exist_ok=True)
    assemble(parts, sr, cfg["fps"], folder, out)
    total = sum(n for _, n in parts) / cfg["fps"]
    print(f"CPU preview {out}: {len(parts)} cuts, {total:.1f}s, {w}x{h}@{cfg['fps']}, espeak voice (not Chatterbox, not T4)")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--preview":
        return preview(sys.argv[1:])
    cfg = json.load(open("settings.json"))
    story = json.load(open("story.json"))
    validate(story, cfg)
    scenes = resolve_cameras(story["scenes"])
    import torch

    if not torch.cuda.is_available() or "T4" not in torch.cuda.get_device_name(0):
        raise RuntimeError("Choose a Colab T4 runtime")
    from chatterbox.tts_turbo import ChatterboxTurboTTS
    from huggingface_hub import snapshot_download

    # The upstream 0.1.6 convenience loader requires login even for public files.
    local = snapshot_download(
        "ResembleAI/chatterbox-turbo",
        revision="749d1c1a46eb10492095d68fbcf55691ccf137cd",
        allow_patterns=["ve.safetensors", "t3_turbo_v1.safetensors", "s3gen_meanflow.safetensors", "*.txt", "*.json"],
    )
    model = ChatterboxTurboTTS.from_local(local, device="cuda")
    lib = C.CDLL("/tmp/render.so")
    w, h = size_for(cfg)
    folder = Path("renders")
    folder.mkdir(exist_ok=True)
    parts = []
    version = b"".join(
        Path("factory/" + f).read_bytes()
        for f in ("render.py", "scene.py", "raster.cu", "creatures.py", "appearance.py", "props.py",
                  "motions.py", "physics.py", "contract.py", "catalog.py")
    )
    for s in scenes:
        ref = Path("public/voices/" + s["voice"] + ".wav")
        key = hashlib.sha256(version + json.dumps([cfg, s], sort_keys=True).encode() + ref.read_bytes()).hexdigest()
        dest = folder / (key + ".mp4")
        frames = folder / (key + ".frames")
        if not (dest.exists() and frames.exists()):
            best = None
            for attempt in range(3):  # a retry with another seed usually shortens the delivery
                torch.manual_seed(int(key[:8], 16) + attempt)
                a = model.generate(s["line"], audio_prompt_path=str(ref)).detach().cpu().numpy().reshape(-1)
                if not np.isfinite(a).all() or len(a) < 0.15 * model.sr or not np.max(np.abs(a)) > 0.005:
                    raise ValueError("Invalid audio")
                if best is None or len(a) < len(best):
                    best = a
                if len(best) / model.sr <= MAX_SHOT - 0.33:
                    break
            a = fit(best, model.sr, s["line"])
            frames.write_text(str(encode(s, a, model.sr, dest, lib, w, h, cfg["fps"])))
        parts.append((dest, int(frames.read_text())))
    assemble(parts, model.sr, cfg["fps"], folder, Path("movie.mp4"))


if __name__ == "__main__":
    main()
