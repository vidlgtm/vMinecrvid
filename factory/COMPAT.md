# COMPAT — library and runtime compatibility (SPEC S13)

Last review date: 2026-12-19 (offline review by the maintainer model; no live Colab session was available).
Re-run this review before changing `requirements.lock`: search for new releases of Chatterbox, torch, numpy, uv and the Colab runtime notes.

| Component | Pinned | Why | Guard |
|---|---|---|---|
| Python | 3.11 (uv venv) | Chatterbox 0.1.6 resolves on 3.11 | cell 1 prints the Colab Python; the venv is isolated from Colab's own packages |
| torch / torchaudio | 2.6.0 (+cu124) | Chatterbox 0.1.6 pins it | cell 2 asserts `torch.__version__` starts with 2.6.0 |
| CUDA driver | >= 12.4 | cu124 wheels | cell 1 reads `nvidia-smi` and stops with a clear message when older |
| chatterbox-tts | 0.1.6, weights revision 749d1c1a... | `from_pretrained` forces a token; `from_local` does not | snapshot pinned in render.py |
| numpy | per `requirements.lock` | isolated venv, not Colab's numpy | `uv pip check` in cell 2 |
| nvcc | Colab's own, `-arch=sm_75` (T4) | CUDA kernel build | cell 1 requires nvcc; build errors stop the notebook |

Unverified: a real Colab T4 run of the new code (this session had no GPU). The owner reported earlier T4 success (SAVE #3) for the previous commit only.
