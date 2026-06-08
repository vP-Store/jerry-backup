#!/usr/bin/env python3
"""🎤 Jerry's Transcriber — Transkribiere Audio/Video mit faster-whisper.

Nutzung:
  # Einzeldatei
  python transcribe.py datei.mp3
  python transcribe.py video.mp4 --model small --language de

  # Ganzer Ordner (alle Videos/Audios)
  python transcribe.py ordner/ --model small --language de
"""

import argparse
import sys
import time
from pathlib import Path

from faster_whisper import WhisperModel


MODELS = {
    "tiny":   "Schnell, ca. 50% Genauigkeit",
    "base":   "Schnell, ca. 70% Genauigkeit",
    "small":  "Ausgewogen, ca. 85% Genauigkeit ⭐",
    "medium": "Genau, ca. 95% Genauigkeit",
    "large-v3": "Maximale Genauigkeit",
}

MEDIA_EXTENSIONS = {".mp3", ".mp4", ".m4a", ".wav", ".ogg", ".webm", ".mov",
                    ".avi", ".mkv", ".flac", ".aac", ".wma"}


def get_model(model_name: str, device: str = "cpu"):
    print(f"  📥 Lade Modell '{model_name}' ({MODELS.get(model_name, '?')})...")
    start = time.time()
    model = WhisperModel(model_name, device=device, compute_type="int8")
    print(f"  ✅ Geladen in {time.time()-start:.1f}s")
    return model


def transcribe(model, filepath: Path, language: str = None):
    print(f"  🎧 {filepath.name} ({filepath.stat().st_size/1024:.0f} KB)")
    print(f"     Sprache: {language or 'auto'}")
    start = time.time()
    segments, info = model.transcribe(
        str(filepath), language=language, beam_size=5,
        vad_filter=True, vad_parameters=dict(min_silence_duration_ms=500),
    )
    print(f"  📊 Sprache: {info.language} ({info.language_probability:.0%}), Dauer: {info.duration:.1f}s")
    result = []
    for seg in segments:
        s, e = int(seg.start), int(seg.end)
        line = f"[{s//60:02d}:{s%60:02d} - {e//60:02d}:{e%60:02d}] {seg.text.strip()}"
        result.append(line)
        print(f"     {line}")
    dur = time.time() - start
    print(f"  ✅ {dur:.1f}s ({info.duration/dur:.1f}x Echtzeit)")
    return "\n".join(result), info


def main():
    parser = argparse.ArgumentParser(
        description="🎤 Jerry's Transcriber",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path", help="Datei oder Ordner")
    parser.add_argument("--model", "-m", default="small", choices=MODELS)
    parser.add_argument("--language", "-l", default=None,
                        help="Sprache (de, en, ...) — auto wenn nicht gesetzt")
    parser.add_argument("--output", "-o", default=None, help="Ausgabe")
    args = parser.parse_args()

    path = Path(args.path)
    if not path.exists():
        print(f"❌ Nicht gefunden: {path}"); sys.exit(1)

    print(f"\n╔══ 🎤 Jerry's Transcriber ══╗")
    if path.is_dir():
        files = sorted(f for ext in MEDIA_EXTENSIONS for f in path.rglob(f"*{ext}"))
        if not files:
            print(f"  Keine Medien in {path}"); return
        print(f"  Batch: {len(files)} Dateien in {path}")
        out_dir = Path(args.output) if args.output else path / "transkripte"
        out_dir.mkdir(exist_ok=True)
        model = get_model(args.model)
        ok = 0
        for i, f in enumerate(files, 1):
            print(f"\n  [{i}/{len(files)}] {f.name}")
            try:
                text, _ = transcribe(model, f, args.language)
                (out_dir / (f.stem + ".txt")).write_text(text, encoding="utf-8")
                ok += 1
            except Exception as e:
                print(f"    ❌ {e}")
        print(f"\n  ✅ {ok}/{len(files)} — Transkripte in: {out_dir}")
    else:
        model = get_model(args.model)
        text, _ = transcribe(model, path, args.language)
        out = Path(args.output) if args.output else path.with_suffix(".txt")
        out.write_text(text, encoding="utf-8")
        print(f"  📄 {out}")


if __name__ == "__main__":
    main()
