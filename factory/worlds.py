"""Local maintainer utility: animated environment swatches for the editor."""

import ctypes as C
import json, subprocess as sp
from math import cos, sin, tau
from scene import Stage, np
from imageio_ffmpeg import get_ffmpeg_exe

raster = C.CDLL("/tmp/preview.so")
buf = np.empty((180, 320, 3), dtype="uint8")
ptr = C.c_void_p
for i, shot in enumerate(json.load(open("public/catalog.json"))["shots"]):
    stage = Stage(shot)
    with sp.Popen(
        [
            get_ffmpeg_exe(),
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "320x180",
            "-r",
            "16",
            "-i",
            "-",
            "-pix_fmt",
            "yuv420p",
            "-c:v",
            "libx264",
            "-crf",
            "20",
            "-movflags",
            "+faststart",
            f"public/worlds/{i}.mp4",
        ],
        stdin=sp.PIPE,
    ) as proc:
        for j in range(32):
            angle = tau * j / 32
            eye = np.array(
                [1.4 * sin(angle), 2.1 + 0.31 * cos(angle), 0.9 + 1.4 * cos(angle)]
            )
            look = np.array([0, 1.9, -10]) - eye
            look /= np.linalg.norm(look)
            right = np.cross(look, [0, 1, 0])
            right /= np.linalg.norm(right)
            up = np.cross(right, look)
            cam = np.array(
                [*eye, *right, *up, *look, *np.ravel(stage.sky), 1.04], dtype="f"
            )
            assert not raster.render(
                320,
                180,
                ptr(cam.ctypes.data),
                ptr(stage.base.ctypes.data),
                len(stage.base),
                ptr(buf.ctypes.data),
            )
            proc.stdin.write(buf)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("world preview failed")
