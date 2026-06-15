"""
audio_converter.py
------------------
Convert MIDI files to audio (WAV/MP3) using available tools.
Supports: FluidSynth (best), pygame fallback, or instructions for manual conversion.
"""

import os
import subprocess
import sys


def midi_to_audio(midi_path: str, output_path: str = None, soundfont: str = None) -> str:
    """
    Convert a MIDI file to audio (WAV).
    
    Tries multiple backends in order:
    1. FluidSynth (highest quality, needs soundfont)
    2. timidity (if available)
    3. Returns instructions for manual conversion
    
    Args:
        midi_path: Path to input MIDI file
        output_path: Path for output audio (default: same name, .wav)
        soundfont: Path to .sf2 soundfont file (for FluidSynth)
    
    Returns:
        Path to output audio file, or None if conversion failed
    """
    if not os.path.exists(midi_path):
        raise FileNotFoundError(f"MIDI file not found: {midi_path}")

    if output_path is None:
        output_path = os.path.splitext(midi_path)[0] + ".wav"

    # --- Try FluidSynth ---
    if _try_fluidsynth(midi_path, output_path, soundfont):
        return output_path

    # --- Try TiMidity ---
    if _try_timidity(midi_path, output_path):
        return output_path

    # --- Fallback: print instructions ---
    print("\n⚠️  No audio converter found. To play your MIDI:")
    print(f"   File: {midi_path}")
    print("\n   Options:")
    print("   1. Open in GarageBand, MuseScore, or any DAW")
    print("   2. Install FluidSynth:")
    print("      macOS:   brew install fluidsynth")
    print("      Ubuntu:  sudo apt install fluidsynth")
    print("      Windows: https://www.fluidsynth.org/")
    print("   3. Install TiMidity++:")
    print("      Ubuntu:  sudo apt install timidity")
    print("   4. Use online converter: https://www.onlineconverter.com/midi-to-mp3")
    print("   5. Play directly in Python:")
    print("      pip install pygame")
    print("      python -c \"import pygame; pygame.mixer.init(); pygame.mixer.music.load('{}'); pygame.mixer.music.play(); import time; time.sleep(30)\"".format(midi_path))
    return None


def _try_fluidsynth(midi_path: str, output_path: str, soundfont: str = None) -> bool:
    """Attempt conversion using FluidSynth."""
    # Common soundfont locations
    sf_candidates = [
        soundfont,
        "/usr/share/sounds/sf2/FluidR3_GM.sf2",
        "/usr/share/soundfonts/FluidR3_GM.sf2",
        "/usr/local/share/sounds/sf2/default.sf2",
        os.path.expanduser("~/soundfonts/GeneralUser.sf2"),
    ]
    sf_path = next((p for p in sf_candidates if p and os.path.exists(p)), None)

    if sf_path is None:
        return False

    try:
        result = subprocess.run(
            ["fluidsynth", "-ni", sf_path, midi_path, "-F", output_path, "-r", "44100"],
            capture_output=True, text=True, timeout=60
        )
        if result.returncode == 0 and os.path.exists(output_path):
            print(f"✅ Audio saved: {output_path}")
            return True
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    return False


def _try_timidity(midi_path: str, output_path: str) -> bool:
    """Attempt conversion using TiMidity++."""
    try:
        result = subprocess.run(
            ["timidity", midi_path, "-Ow", "-o", output_path],
            capture_output=True, text=True, timeout=60
        )
        if result.returncode == 0 and os.path.exists(output_path):
            print(f"✅ Audio saved: {output_path}")
            return True
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    return False


def play_midi_pygame(midi_path: str):
    """Play a MIDI file using pygame (if installed)."""
    try:
        import pygame
        pygame.mixer.init()
        pygame.mixer.music.load(midi_path)
        pygame.mixer.music.play()
        print(f"▶️  Playing: {midi_path}")
        print("   Press Ctrl+C to stop.")
        import time
        while pygame.mixer.music.get_busy():
            time.sleep(0.5)
    except ImportError:
        print("pygame not installed. Run: pip install pygame")
    except Exception as e:
        print(f"Playback error: {e}")
