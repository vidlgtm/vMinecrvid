import os, json, re, ctypes as C, subprocess as sp, sys, hashlib, math, shutil
from pathlib import Path
from scene import Stage, np
from catalog import worlds, actions, cameras, voices
import soundfile as sf


def validate(story, cfg):
    def need(ok, key):
        if not ok:
            raise ValueError("Invalid " + key)

    need(cfg["orientation"] in ("landscape", "portrait"), "orientation")
    need(cfg["height"] in (720, 1080) and cfg["fps"] in (24, 30), "format")
    need(
        isinstance(story["title"], str)
        and type(story["scenes"]) == list
        and story["scenes"],
        "story",
    )
    for i, s in enumerate(story["scenes"], 1):
        for k, v in [
            ("world", worlds),
            ("action", actions),
            ("camera", cameras),
            ("voice", voices),
        ]:
            need(s[k] in v, f"scene {i}: {k}")
        need(type(s["hero"]) == int and 0 <= s["hero"] < 10000, f"hero {i}")
        line = s["line"]
        clean = re.sub(r"\[(laugh|chuckle|cough)\]", "", line)
        need(
            len(line) <= 100
            and len(clean.split()) <= 12
            and re.search("[A-Za-z]", clean)
            and not re.search(r"[\[\]]", clean)
            and line.isascii(),
            f"English dialogue {i}",
        )


def encode(s, audio, rate, dest, lib, w, h, fps, seconds=0):
    ff = shutil.which("ffmpeg") or __import__("imageio_ffmpeg").get_ffmpeg_exe()
    n = max(round(seconds * fps), math.ceil((len(audio) / rate + 0.32) * fps))
    dur = n / fps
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


def main():
    cfg = json.load(open("settings.json"))
    story = json.load(open("story.json"))
    validate(story, cfg)
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        i = int(sys.argv[2])
        s = json.load(open(f"examples/{i+1:02}.json"))["scenes"][0]
        audio, rate = sf.read(f"/tmp/line{i}.wav")
        encode(
            s,
            audio,
            rate,
            Path(f"public/clips/{i}.mp4"),
            C.CDLL("/tmp/preview.so"),
            960,
            540,
            24,
            3,
        )
        return
    import torch

    if not torch.cuda.is_available() or "T4" not in torch.cuda.get_device_name(0):
        raise RuntimeError("Choose a Colab T4 runtime")
    from chatterbox.tts_turbo import ChatterboxTurboTTS
    from huggingface_hub import snapshot_download

    # The upstream 0.1.6 convenience loader requires login even for public files.
    local = snapshot_download(
        "ResembleAI/chatterbox-turbo",
        revision="749d1c1a46eb10492095d68fbcf55691ccf137cd",
        allow_patterns=[
            "ve.safetensors",
            "t3_turbo_v1.safetensors",
            "s3gen_meanflow.safetensors",
            "*.txt",
            "*.json",
        ],
    )
    model = ChatterboxTurboTTS.from_local(local, device="cuda")
    lib = C.CDLL("/tmp/render.so")
    h = cfg["height"]
    w = h * 16 // 9
    if cfg["orientation"] == "portrait":
        w, h = h, w
    folder = Path("renders")
    folder.mkdir(exist_ok=True)
    parts = []
    version = b"".join(
        Path("factory/" + f).read_bytes()
        for f in ("render.py", "scene.py", "raster.cu")
    )
    for s in story["scenes"]:
        ref = Path("public/voices/" + s["voice"] + ".wav")
        key = hashlib.sha256(
            version + json.dumps([cfg, s], sort_keys=True).encode() + ref.read_bytes()
        ).hexdigest()
        dest = folder / (key + ".mp4")
        if not dest.exists():
            torch.manual_seed(int(key[:8], 16))
            a = (
                model.generate(s["line"], audio_prompt_path=str(ref))
                .detach()
                .cpu()
                .numpy()
                .reshape(-1)
            )
            if (
                not np.isfinite(a).all()
                or len(a) < 0.15 * model.sr
                or not np.max(np.abs(a)) > 0.005
            ):
                raise ValueError("Invalid audio")
            encode(s, a, model.sr, dest, lib, w, h, cfg["fps"])
        parts.append(dest)
    # Decode each AAC track independently to remove encoder priming; rebuild one continuous soundtrack.
    with open(folder / "audio.pcm", "wb") as track:
        for dest in parts:
            frames = int(
                sp.check_output(
                    [
                        "ffprobe",
                        "-v",
                        "error",
                        "-select_streams",
                        "v:0",
                        "-show_entries",
                        "stream=nb_frames",
                        "-of",
                        "csv=p=0",
                        str(dest),
                    ]
                )
            )
            size = 2 * round(frames * model.sr / cfg["fps"])
            samples = sp.check_output(
                [
                    "ffmpeg",
                    "-loglevel",
                    "error",
                    "-i",
                    str(dest),
                    "-f",
                    "s16le",
                    "-ac",
                    "1",
                    "-ar",
                    str(model.sr),
                    "-",
                ]
            )
            track.write(samples[:size].ljust(size, b"\0"))
    (folder / "list.txt").write_text(
        "".join(
            f'file {p.name}\nduration {float(sp.check_output(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=duration","-of","csv=p=0",str(p)])):.6f}\n'
            for p in parts
        )
    )
    sp.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "concat",
            "-safe",
            "1",
            "-i",
            "renders/list.txt",
            "-f",
            "s16le",
            "-ar",
            str(model.sr),
            "-ac",
            "1",
            "-i",
            "renders/audio.pcm",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-movflags",
            "+faststart",
            "movie.mp4",
        ],
        check=True,
    )


if __name__ == "__main__":
    main()
