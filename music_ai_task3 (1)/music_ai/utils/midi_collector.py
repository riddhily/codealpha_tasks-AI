"""
midi_collector.py
-----------------
Utilities for collecting and managing MIDI datasets.
Includes synthetic MIDI generation for demo/testing purposes.
"""

import os
import random
import numpy as np


def generate_synthetic_midi_demo(output_dir: str, num_files: int = 10):
    """
    Generate synthetic MIDI-like note sequences for demo purposes
    when no real MIDI files are available.
    Uses mido to create actual MIDI files.
    """
    try:
        import mido
        from mido import MidiFile, MidiTrack, Message
    except ImportError:
        print("mido not installed. Run: pip install mido")
        return []

    os.makedirs(output_dir, exist_ok=True)

    # Musical scales for variety
    scales = {
        "C_major":    [60, 62, 64, 65, 67, 69, 71, 72],
        "A_minor":    [57, 59, 60, 62, 64, 65, 67, 69],
        "G_major":    [55, 57, 59, 60, 62, 64, 66, 67],
        "D_dorian":   [50, 52, 53, 55, 57, 59, 60, 62],
        "blues":      [60, 63, 65, 66, 67, 70, 72, 75],
        "pentatonic": [60, 62, 64, 67, 69, 72, 74, 76],
        "jazz":       [60, 62, 63, 65, 67, 68, 70, 72],
    }

    tempo = 500000  # 120 BPM
    ticks_per_beat = 480
    durations = [240, 480, 960, 120]  # 16th, 8th, quarter, 32nd

    created_files = []
    scale_names = list(scales.keys())

    for i in range(num_files):
        mid = MidiFile(ticks_per_beat=ticks_per_beat)
        track = MidiTrack()
        mid.tracks.append(track)

        # Set tempo
        track.append(mido.MetaMessage('set_tempo', tempo=tempo, time=0))

        # Pick a scale
        scale_name = scale_names[i % len(scale_names)]
        scale = scales[scale_name]

        # Expand scale across 2 octaves
        extended = scale + [n + 12 for n in scale]

        # Generate a melody with some structure
        num_notes = random.randint(60, 120)
        prev_idx = random.randint(0, len(extended) - 1)

        for j in range(num_notes):
            # Prefer stepwise motion (more musical)
            step = random.choices([-2, -1, 0, 1, 2], weights=[1, 3, 2, 3, 1])[0]
            idx = max(0, min(len(extended) - 1, prev_idx + step))
            pitch = extended[idx]
            prev_idx = idx

            velocity = random.randint(60, 100)
            duration = random.choice(durations)

            track.append(Message('note_on',  note=pitch, velocity=velocity, time=0))
            track.append(Message('note_off', note=pitch, velocity=0, time=duration))

        filepath = os.path.join(output_dir, f"synthetic_{scale_name}_{i+1}.mid")
        mid.save(filepath)
        created_files.append(filepath)
        print(f"  Created: {os.path.basename(filepath)}")

    print(f"\n✅ Generated {len(created_files)} synthetic MIDI files in '{output_dir}'")
    return created_files


def list_midi_files(directory: str) -> list:
    """Recursively find all MIDI files in a directory."""
    midi_files = []
    for root, _, files in os.walk(directory):
        for fname in files:
            if fname.lower().endswith(('.mid', '.midi')):
                midi_files.append(os.path.join(root, fname))
    return sorted(midi_files)


def print_midi_info(filepath: str):
    """Print basic info about a MIDI file using music21."""
    try:
        from music21 import converter
        score = converter.parse(filepath)
        print(f"\nFile: {os.path.basename(filepath)}")
        print(f"  Parts: {len(score.parts)}")
        print(f"  Total notes: {len(score.flat.notes)}")
    except Exception as e:
        print(f"  Could not parse {filepath}: {e}")
