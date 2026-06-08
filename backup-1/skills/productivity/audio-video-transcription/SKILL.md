---
name: audio-video-transcription
description: "Transcribe audio and video files locally using faster-whisper. Single-file and batch-folder modes. No API key required, runs on CPU."
version: 1.0.0
author: Jerry
license: MIT
platforms: [windows, linux, macos]
prerequisites:
  - pip install faster-whisper
metadata:
  hermes:
    tags: [transcription, audio, video, whisper, stt, speech-to-text]
---

# Audio/Video Transcription 🎤

Transcribe audio and video files locally using **faster-whisper** (OpenAI Whisper reimplementation in CTranslate2, 4x faster with identical accuracy). No API key, no internet required after model download.

## Quick Start

```bash
# Install
pip install faster-whisper

# Single file
python scripts/transcribe.py aufnahme.mp3

# Batch folder (all media files)
python scripts/transcribe.py /pfad/zum/ordner/ --language de
```

## Script (`scripts/transcribe.py`)

The companion script supports both single-file and batch-folder modes. Auto-detects whether the argument is a file or directory.

### Single File Mode

```bash
python transcribe.py video.mp4
python transcribe.py aufnahme.mp3 --model medium --language de
python transcribe.py podcast.m4a --model large-v3 -o podcast.txt
```

### Batch Folder Mode

Pass a directory instead of a file:

```bash
python transcribe.py /d/ordner-mit-videos/ --model small --language de
python transcribe.py . --model small --language de
```

All media files are found recursively. Transcriptions save to `transkripte/` subfolder.

### Supported Formats

`mp3`, `mp4`, `m4a`, `wav`, `ogg`, `webm`, `mov`, `avi`, `mkv`, `flac`, `aac`, `wma`

## Model Selection

| Model | Speed | Accuracy | When to use |
|-------|-------|----------|-------------|
| `tiny` | ⚡⚡⚡ Extrem fast | ~50% | Testing, quick previews |
| `base` | ⚡⚡ Very fast | ~70% | Casual transcription |
| `small` | ⚡ Fast | ~85% | **Default — balanced** |
| `medium` | 🐢 Slower | ~95% | Important content |
| `large-v3` | 🐌 Slow | ~99% | Maximum quality |

Models are downloaded once on first use (cached in `~/.cache/huggingface/`). Subsequent loads take seconds.

## Performance (CPU, int8 quantization)

| Model | Load time (first) | Load time (cached) | 1min audio |
|-------|-------------------|--------------------|------------|
| tiny  | ~30s              | ~1s                | ~3s (20x)  |
| base  | ~45s              | ~2s                | ~5s (12x)  |
| small | ~200s             | ~3s                | ~17s (3.6x)|
| medium| ~300s             | ~5s                | ~30s (2x)  |

First load includes model download from Hugging Face Hub. Cached loads use local files only.

## VAD (Voice Activity Detection)

The script uses VAD filter by default to:
- Remove silence/gaps between speech
- Improve timestamp accuracy
- Speed up processing (less text to decode)

`vad_filter=True` with `min_silence_duration_ms=500` removes pauses >500ms.

## Pitfalls

- **First model download is slow**: The model must download from Hugging Face Hub (~100MB-3GB depending on model size). Subsequent loads are instant from cache.
- **Disk space**: Models take space: tiny=~150MB, small=~500MB, large-v3=~3GB.
- **HF_TOKEN recommended**: Unauthenticated downloads are rate-limited. Set `HF_TOKEN` env var for faster downloads: `export HF_TOKEN=hf_...`
- **Symlinks warning on Windows**: `huggingface_hub` warns about symlinks not being supported without Developer Mode. This is cosmetic — caching still works (just uses more disk space). Ignore the warning or enable Developer Mode in Windows settings.
- **No GPU detection on some Windows systems**: `device="cuda"` requires NVIDIA GPU + CUDA toolkit. Falls back to CPU if not available. CPU with `int8` quantization is fast enough for short clips.
- **Batch mode loads model once**: If the script is stopped mid-batch, the model must reload on restart. For many files, consider smaller model (small/base) to balance speed vs accuracy.
- **Very long files (>1 hour)**: On CPU with limited RAM, use `tiny` or `base` model for files longer than 30 minutes. `large-v3` may exhaust memory.
