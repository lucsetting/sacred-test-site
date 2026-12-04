#!/usr/bin/env python3
"""Monta um áudio guiado da Library a partir do roteiro e das falas já geradas.

    python3 tools/audio/build.py split <roteiro.txt>            lista as falas (uma por parágrafo), em JSON
    python3 tools/audio/build.py join <roteiro.txt> <pasta>     junta <pasta>/NNN.mp3 com os silêncios
                                                                e grava app/assets/audio/<roteiro>.mp3

Roteiro: um parágrafo por fala; uma linha sozinha "[pause N]" é um silêncio de N segundos.
Entre duas falas seguidas entra um respiro de GAP segundos. A voz é gerada fora daqui
(Higgsfield, ElevenLabs v4 Turbo, voz "Nora", estabilidade 0.7), uma fala por arquivo.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GAP, LEAD, TAIL = 1.4, 1.5, 4.0
PAUSE = re.compile(r"^\[pause (\d+)\]$")


def parts(script):
    """[('say', texto) | ('pause', segundos)] na ordem do roteiro."""
    out = []
    for block in re.split(r"\n\s*\n", Path(script).read_text(encoding="utf-8").strip()):
        block = " ".join(block.split())
        found = PAUSE.match(block)
        out.append(("pause", int(found.group(1))) if found else ("say", block))
    return out


def silence(seconds, folder, n):
    file = folder / f"silence-{n}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                    "-t", f"{seconds:.2f}", file], check=True)
    return file


def join(script, voices):
    voices = Path(voices)
    sequence, said = [], 0
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        sequence.append(silence(LEAD, tmp, "lead"))
        items = parts(script)
        for i, (kind, value) in enumerate(items):
            if kind == "pause":
                sequence.append(silence(value, tmp, i))
                continue
            wav = tmp / f"say-{said:03d}.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voices / f"{said:03d}.mp3", "-ac", "1", "-ar", "44100",
                            wav], check=True)
            sequence.append(wav)
            said += 1
            if i + 1 < len(items) and items[i + 1][0] == "say":
                sequence.append(silence(GAP, tmp, i))
        sequence.append(silence(TAIL, tmp, "tail"))
        listing = tmp / "list.txt"
        listing.write_text("".join(f"file '{f}'\n" for f in sequence))
        out = ROOT / "app" / "assets" / "audio" / (Path(script).stem + ".mp3")
        out.parent.mkdir(parents=True, exist_ok=True)
        # loudnorm: mesmo volume nos quatro áudios, confortável no fone
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", listing,
                        "-af", "loudnorm=I=-19:TP=-2:LRA=11", "-ac", "1", "-ar", "44100", "-b:a", "64k", out],
                       check=True)
    seconds = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    out], capture_output=True, text=True, check=True).stdout)
    print(f"{out.relative_to(ROOT)}: {said} falas, {seconds / 60:.1f} min")


if __name__ == "__main__":
    command, script = sys.argv[1], sys.argv[2]
    if command == "split":
        print(json.dumps([value for kind, value in parts(script) if kind == "say"], ensure_ascii=False, indent=1))
    else:
        join(script, sys.argv[3])
