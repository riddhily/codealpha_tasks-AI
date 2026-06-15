"""
03_generate_music.py
====================
TASK 3 — Step 3: Generate New Music

Loads the trained LSTM model and generates novel music sequences.
Converts the generated note tokens back to a MIDI file.

Usage:
    python 03_generate_music.py [--num_notes 200] [--temperature 1.0]
"""

import os
import sys
import json
import argparse
import random
import numpy as np
from datetime import datetime

# ──────────────────────────────────────────────
# Argument parsing
# ──────────────────────────────────────────────
parser = argparse.ArgumentParser(description="Generate music using trained LSTM model")
parser.add_argument("--data_dir",    default="data",    help="Directory with preprocessed data")
parser.add_argument("--model_dir",   default="models",  help="Directory with saved model")
parser.add_argument("--output_dir",  default="output",  help="Directory to save generated MIDI")
parser.add_argument("--num_notes",   type=int,   default=200, help="Number of notes to generate")
parser.add_argument("--temperature", type=float, default=1.0, help="Sampling temperature (0.5=conservative, 1.5=creative)")
parser.add_argument("--seed",        type=int,   default=None, help="Random seed for reproducibility")
parser.add_argument("--tempo",       type=int,   default=120,  help="MIDI tempo (BPM)")
args = parser.parse_args()

DATA_DIR    = args.data_dir
MODEL_DIR   = args.model_dir
OUTPUT_DIR  = args.output_dir
NUM_NOTES   = args.num_notes
TEMPERATURE = args.temperature
SEED        = args.seed
TEMPO       = args.tempo

if SEED is not None:
    random.seed(SEED)
    np.random.seed(SEED)

os.makedirs(OUTPUT_DIR, exist_ok=True)

print("=" * 60)
print("  TASK 3 — Step 3: Generate Music")
print("=" * 60)
print(f"  Notes to generate : {NUM_NOTES}")
print(f"  Temperature       : {TEMPERATURE}")
print(f"  Tempo             : {TEMPO} BPM")


# ──────────────────────────────────────────────
# 1. Load Vocabulary & Training Data
# ──────────────────────────────────────────────
print("\n📂 Loading vocabulary and model...")

vocab_path = os.path.join(DATA_DIR, "vocab.json")
if not os.path.exists(vocab_path):
    print("❌ vocab.json not found. Run 01_data_preprocessing.py first.")
    sys.exit(1)

with open(vocab_path) as f:
    vocab_data = json.load(f)

vocab       = vocab_data["vocab"]
token_to_int = vocab_data["token_to_int"]
int_to_token = {int(k): v for k, v in vocab_data["int_to_token"].items()}
VOCAB_SIZE  = vocab_data["vocab_size"]
SEQ_LENGTH  = vocab_data["seq_length"]

# Load training sequences to pick a seed
X = np.load(os.path.join(DATA_DIR, "X_train.npy"))
print(f"   Vocabulary size : {VOCAB_SIZE}")
print(f"   Sequence length : {SEQ_LENGTH}")


# ──────────────────────────────────────────────
# 2. Load Trained Model
# ──────────────────────────────────────────────
try:
    import tensorflow as tf
    from tensorflow import keras
except ImportError:
    print("TensorFlow not installed. Run: pip install tensorflow")
    sys.exit(1)

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

model_path = os.path.join(MODEL_DIR, "best_model.keras")
if not os.path.exists(model_path):
    model_path = os.path.join(MODEL_DIR, "final_model.keras")
if not os.path.exists(model_path):
    print("❌ No trained model found. Run 02_train_model.py first.")
    sys.exit(1)

model = keras.models.load_model(model_path)
print(f"   ✅ Model loaded: {model_path}")


# ──────────────────────────────────────────────
# 3. Generate Note Sequence
# ──────────────────────────────────────────────
def sample_with_temperature(logits: np.ndarray, temperature: float = 1.0) -> int:
    """
    Sample from a probability distribution with temperature scaling.
    
    temperature < 1.0  → more conservative (picks high-probability notes)
    temperature = 1.0  → model's learned distribution
    temperature > 1.0  → more creative/random
    """
    if temperature <= 0:
        return int(np.argmax(logits))

    # Apply temperature
    logits = np.log(logits + 1e-10) / temperature
    # Softmax
    exp_logits = np.exp(logits - np.max(logits))
    probs = exp_logits / exp_logits.sum()
    return int(np.random.choice(len(probs), p=probs))


def generate_sequence(model, seed_sequence: np.ndarray, num_notes: int,
                      temperature: float = 1.0) -> list:
    """
    Autoregressively generate a note sequence.
    
    Args:
        model: Trained Keras model
        seed_sequence: Starting sequence of shape (seq_length,)
        num_notes: Number of tokens to generate
        temperature: Sampling temperature
    
    Returns:
        List of integer token IDs
    """
    generated = list(seed_sequence)
    current_seq = list(seed_sequence)

    for i in range(num_notes):
        # Prepare input
        inp = np.array([current_seq[-SEQ_LENGTH:]], dtype=np.int32)

        # Predict
        probs = model.predict(inp, verbose=0)[0]

        # Sample next token
        next_token = sample_with_temperature(probs, temperature)
        generated.append(next_token)
        current_seq.append(next_token)

        if (i + 1) % 50 == 0:
            print(f"   Generated {i+1}/{num_notes} notes...")

    return generated[SEQ_LENGTH:]  # Return only newly generated


# Pick a random seed sequence from training data
seed_idx = random.randint(0, len(X) - 1)
seed_sequence = X[seed_idx]
print(f"\n🎲 Seed sequence index: {seed_idx}")
print("   Seed tokens (first 5):", [int_to_token[t] for t in seed_sequence[:5]])

print(f"\n🎵 Generating {NUM_NOTES} notes (temperature={TEMPERATURE})...")
generated_ids = generate_sequence(model, seed_sequence, NUM_NOTES, TEMPERATURE)
generated_tokens = [int_to_token[i] for i in generated_ids]

print(f"\n   Generated tokens (first 10):")
for i, tok in enumerate(generated_tokens[:10]):
    print(f"     [{i}] {tok}")


# ──────────────────────────────────────────────
# 4. Convert Tokens → MIDI
# ──────────────────────────────────────────────
def tokens_to_midi(tokens: list, output_path: str, tempo_bpm: int = 120):
    """
    Convert a list of note tokens back to a MIDI file.
    
    Token format:
      "C4.0.5"          → Note C4, duration 0.5 quarter notes
      "CHORD:C4.E4.G4.1.0" → Chord C4+E4+G4, duration 1.0
      "REST.0.5"        → Rest, duration 0.5
    """
    try:
        from music21 import stream, note, chord, tempo as m21tempo, meter
    except ImportError:
        print("music21 not installed.")
        return False

    s = stream.Stream()
    s.append(m21tempo.MetronomeMark(number=tempo_bpm))
    s.append(meter.TimeSignature('4/4'))

    fallback_dur = 0.5

    for token in tokens:
        try:
            if token.startswith("CHORD:"):
                # Parse chord
                chord_part = token[6:]  # Remove "CHORD:"
                parts = chord_part.rsplit(".", 1)
                pitches_str = parts[0].split(".")
                dur = float(parts[1]) if len(parts) > 1 else fallback_dur
                dur = max(0.125, min(dur, 4.0))

                pitches = []
                for p_str in pitches_str:
                    try:
                        n = note.Note(p_str)
                        pitches.append(n.pitch)
                    except Exception:
                        pass
                if pitches:
                    c = chord.Chord(pitches)
                    c.duration.quarterLength = dur
                    s.append(c)

            elif token.startswith("REST"):
                parts = token.split(".")
                dur = float(parts[1]) if len(parts) > 1 else fallback_dur
                dur = max(0.125, min(dur, 4.0))
                r = note.Rest()
                r.duration.quarterLength = dur
                s.append(r)

            else:
                # Single note: "C4.0.5"
                parts = token.rsplit(".", 1)
                pitch_str = parts[0]
                dur = float(parts[1]) if len(parts) > 1 else fallback_dur
                dur = max(0.125, min(dur, 4.0))
                n = note.Note(pitch_str)
                n.duration.quarterLength = dur
                s.append(n)

        except Exception:
            # Skip malformed tokens
            continue

    s.write('midi', fp=output_path)
    return True


timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
output_path = os.path.join(OUTPUT_DIR, f"generated_music_{timestamp}.mid")

print(f"\n💾 Converting to MIDI: {output_path}")
success = tokens_to_midi(generated_tokens, output_path, TEMPO)

if success and os.path.exists(output_path):
    size_kb = os.path.getsize(output_path) / 1024
    print(f"   ✅ MIDI saved ({size_kb:.1f} KB): {output_path}")
else:
    print("   ❌ Failed to create MIDI. Check music21 installation.")
    sys.exit(1)


# ──────────────────────────────────────────────
# 5. Save Generation Report
# ──────────────────────────────────────────────
report = {
    "timestamp": timestamp,
    "model": model_path,
    "num_notes_generated": NUM_NOTES,
    "temperature": TEMPERATURE,
    "tempo_bpm": TEMPO,
    "seed_index": int(seed_idx),
    "output_file": output_path,
    "generated_tokens_preview": generated_tokens[:20],
    "vocab_size": VOCAB_SIZE,
}
report_path = os.path.join(OUTPUT_DIR, f"generation_report_{timestamp}.json")
with open(report_path, "w") as f:
    json.dump(report, f, indent=2)
print(f"   ✅ Report saved: {report_path}")


# ──────────────────────────────────────────────
# 6. Try Audio Playback
# ──────────────────────────────────────────────
print("\n🔊 Attempting audio conversion...")
sys.path.insert(0, os.path.dirname(__file__))
from utils.audio_converter import midi_to_audio

audio_path = os.path.join(OUTPUT_DIR, f"generated_music_{timestamp}.wav")
midi_to_audio(output_path, audio_path)


# ──────────────────────────────────────────────
# Summary
# ──────────────────────────────────────────────
print("\n" + "=" * 60)
print("  ✅ Music Generation Complete!")
print("=" * 60)
print(f"  MIDI file  : {output_path}")
print(f"  Notes gen  : {len(generated_tokens)}")
print(f"  Temperature: {TEMPERATURE}")
print(f"  Tempo      : {TEMPO} BPM")
print()
print("  🎹 To play your MIDI:")
print("     - Open in GarageBand, MuseScore, VLC, or any DAW")
print("     - Or: pip install pygame")
print("       python -c \"from utils.audio_converter import play_midi_pygame;")
print(f"                   play_midi_pygame('{output_path}')\"")
print("=" * 60)
