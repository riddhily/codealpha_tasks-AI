"""
01_data_preprocessing.py
========================
TASK 3 — Step 1: Data Collection & Preprocessing

Parses MIDI files using music21, extracts note/chord sequences,
and prepares encoded training data for the LSTM model.

Usage:
    python 01_data_preprocessing.py [--midi_dir data/midi] [--output_dir data]
"""

import os
import sys
import json
import pickle
import argparse
import numpy as np
import matplotlib.pyplot as plt
from collections import Counter

# ──────────────────────────────────────────────
# Argument parsing
# ──────────────────────────────────────────────
parser = argparse.ArgumentParser(description="Preprocess MIDI files for AI music generation")
parser.add_argument("--midi_dir",  default="data/midi", help="Directory containing MIDI files")
parser.add_argument("--output_dir", default="data",     help="Directory to save preprocessed data")
parser.add_argument("--seq_len",   type=int, default=50, help="Sequence length for training windows")
parser.add_argument("--generate_demo", action="store_true", help="Generate synthetic MIDI if none found")
args = parser.parse_args()

MIDI_DIR    = args.midi_dir
OUTPUT_DIR  = args.output_dir
SEQ_LENGTH  = args.seq_len

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(MIDI_DIR,   exist_ok=True)

print("=" * 60)
print("  TASK 3 — Step 1: MIDI Data Preprocessing")
print("=" * 60)


# ──────────────────────────────────────────────
# 1. Collect MIDI files
# ──────────────────────────────────────────────
def collect_midi_files(directory: str) -> list:
    """Find all MIDI files in directory recursively."""
    files = []
    for root, _, names in os.walk(directory):
        for name in names:
            if name.lower().endswith(('.mid', '.midi')):
                files.append(os.path.join(root, name))
    return sorted(files)


midi_files = collect_midi_files(MIDI_DIR)

if not midi_files or args.generate_demo:
    print(f"\n⚠️  No MIDI files found in '{MIDI_DIR}'.")
    print("   Generating synthetic MIDI dataset for demonstration...\n")
    from utils.midi_collector import generate_synthetic_midi_demo
    generate_synthetic_midi_demo(MIDI_DIR, num_files=15)
    midi_files = collect_midi_files(MIDI_DIR)

print(f"\n📂 Found {len(midi_files)} MIDI file(s):")
for f in midi_files:
    print(f"   • {os.path.basename(f)}")


# ──────────────────────────────────────────────
# 2. Parse MIDI → Note Sequences (music21)
# ──────────────────────────────────────────────
def parse_midi_file(filepath: str) -> list:
    """
    Parse a MIDI file and extract a sequence of note tokens.
    
    Each token is a string like:
      - "C4"          (single note, pitch only)
      - "C4.0.5"      (pitch.offset.duration, more detailed)
      - "C4+E4+G4"    (chord)
    
    Returns list of token strings.
    """
    try:
        from music21 import converter, chord, note, stream
    except ImportError:
        print("music21 not installed. Run: pip install music21")
        sys.exit(1)

    try:
        score = converter.parse(filepath)
    except Exception as e:
        print(f"   ⚠️  Skipping {os.path.basename(filepath)}: {e}")
        return []

    notes_out = []

    # Flatten to single stream and iterate
    elements = score.flat.notesAndRests

    for element in elements:
        if isinstance(element, note.Note):
            # Single note: encode as "Pitch.Duration"
            pitch_name = str(element.pitch)
            dur = round(float(element.duration.quarterLength), 2)
            token = f"{pitch_name}.{dur}"
            notes_out.append(token)

        elif isinstance(element, chord.Chord):
            # Chord: encode sorted pitches joined by "+"
            pitches = ".".join(str(p) for p in sorted(element.pitches, key=lambda p: p.ps))
            dur = round(float(element.duration.quarterLength), 2)
            token = f"CHORD:{pitches}.{dur}"
            notes_out.append(token)

        elif isinstance(element, note.Rest):
            dur = round(float(element.duration.quarterLength), 2)
            notes_out.append(f"REST.{dur}")

    return notes_out


print("\n🎵 Parsing MIDI files...")
all_notes = []
file_note_counts = {}

for filepath in midi_files:
    tokens = parse_midi_file(filepath)
    fname = os.path.basename(filepath)
    file_note_counts[fname] = len(tokens)
    all_notes.extend(tokens)
    print(f"   ✓ {fname}: {len(tokens)} tokens")

print(f"\n📊 Total tokens extracted: {len(all_notes)}")


# ──────────────────────────────────────────────
# 3. Build Vocabulary & Encode
# ──────────────────────────────────────────────
print("\n🔤 Building vocabulary...")

# Count token frequencies
token_counts = Counter(all_notes)
print(f"   Unique tokens: {len(token_counts)}")
print(f"   Most common tokens:")
for token, count in token_counts.most_common(10):
    print(f"     '{token}': {count}")

# Create mappings
vocab = sorted(token_counts.keys())
token_to_int = {t: i for i, t in enumerate(vocab)}
int_to_token = {i: t for t, i in token_to_int.items()}
vocab_size = len(vocab)
print(f"\n   Vocabulary size: {vocab_size}")

# Encode full sequence
encoded = [token_to_int[t] for t in all_notes]


# ──────────────────────────────────────────────
# 4. Create Training Sequences (Sliding Window)
# ──────────────────────────────────────────────
print(f"\n🪟 Creating training sequences (window={SEQ_LENGTH})...")

X, y = [], []
for i in range(len(encoded) - SEQ_LENGTH):
    X.append(encoded[i : i + SEQ_LENGTH])
    y.append(encoded[i + SEQ_LENGTH])

X = np.array(X, dtype=np.int32)
y = np.array(y, dtype=np.int32)

print(f"   Training samples: {len(X)}")
print(f"   X shape: {X.shape}")
print(f"   y shape: {y.shape}")

if len(X) < 100:
    print("\n⚠️  WARNING: Very few training samples.")
    print("   Add more MIDI files for better results.")
    print("   Minimum recommended: ~500 notes per MIDI file, 10+ files.")


# ──────────────────────────────────────────────
# 5. Save Preprocessed Data
# ──────────────────────────────────────────────
print("\n💾 Saving preprocessed data...")

# Save arrays
np.save(os.path.join(OUTPUT_DIR, "X_train.npy"), X)
np.save(os.path.join(OUTPUT_DIR, "y_train.npy"), y)
np.save(os.path.join(OUTPUT_DIR, "all_notes.npy"), np.array(all_notes))

# Save vocabulary mappings
with open(os.path.join(OUTPUT_DIR, "vocab.json"), "w") as f:
    json.dump({
        "vocab": vocab,
        "token_to_int": token_to_int,
        "int_to_token": {str(k): v for k, v in int_to_token.items()},
        "vocab_size": vocab_size,
        "seq_length": SEQ_LENGTH,
        "total_tokens": len(all_notes),
        "num_files": len(midi_files),
    }, f, indent=2)

print(f"   ✅ X_train.npy    → shape {X.shape}")
print(f"   ✅ y_train.npy    → shape {y.shape}")
print(f"   ✅ vocab.json     → {vocab_size} tokens")


# ──────────────────────────────────────────────
# 6. Visualization: Dataset Analysis
# ──────────────────────────────────────────────
print("\n📈 Generating dataset analysis plots...")

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("MIDI Dataset Analysis", fontsize=16, fontweight='bold')

# Plot 1: Token frequency distribution
ax1 = axes[0, 0]
top_tokens = token_counts.most_common(30)
labels, counts = zip(*top_tokens)
ax1.bar(range(len(labels)), counts, color='steelblue', alpha=0.8)
ax1.set_xticks(range(len(labels)))
ax1.set_xticklabels(labels, rotation=90, fontsize=7)
ax1.set_title("Top 30 Most Common Tokens")
ax1.set_xlabel("Token")
ax1.set_ylabel("Frequency")
ax1.grid(axis='y', alpha=0.3)

# Plot 2: Notes per file
ax2 = axes[0, 1]
fnames = list(file_note_counts.keys())
fcounts = list(file_note_counts.values())
bars = ax2.bar(range(len(fnames)), fcounts, color='coral', alpha=0.8)
ax2.set_xticks(range(len(fnames)))
ax2.set_xticklabels([f[:15] for f in fnames], rotation=45, ha='right', fontsize=8)
ax2.set_title("Tokens per MIDI File")
ax2.set_xlabel("File")
ax2.set_ylabel("Token Count")
ax2.grid(axis='y', alpha=0.3)

# Plot 3: Encoded sequence (first 500 tokens)
ax3 = axes[1, 0]
ax3.plot(encoded[:500], color='purple', alpha=0.7, linewidth=0.8)
ax3.set_title("Encoded Token Sequence (first 500)")
ax3.set_xlabel("Position")
ax3.set_ylabel("Token ID")
ax3.grid(alpha=0.3)

# Plot 4: Vocabulary coverage
ax4 = axes[1, 1]
freq_vals = sorted(token_counts.values(), reverse=True)
cumulative = np.cumsum(freq_vals) / sum(freq_vals) * 100
ax4.plot(range(1, len(freq_vals)+1), cumulative, color='green', linewidth=2)
ax4.axhline(y=80, color='red', linestyle='--', alpha=0.7, label='80% coverage')
ax4.axhline(y=95, color='orange', linestyle='--', alpha=0.7, label='95% coverage')
ax4.set_title("Vocabulary Coverage Curve")
ax4.set_xlabel("Number of Unique Tokens")
ax4.set_ylabel("% of Total Tokens Covered")
ax4.legend()
ax4.grid(alpha=0.3)

plt.tight_layout()
plot_path = os.path.join(OUTPUT_DIR, "note_distribution.png")
plt.savefig(plot_path, dpi=150, bbox_inches='tight')
plt.close()
print(f"   ✅ Saved: {plot_path}")


# ──────────────────────────────────────────────
# Summary
# ──────────────────────────────────────────────
print("\n" + "=" * 60)
print("  ✅ Preprocessing Complete!")
print("=" * 60)
print(f"  MIDI files processed : {len(midi_files)}")
print(f"  Total tokens         : {len(all_notes)}")
print(f"  Vocabulary size      : {vocab_size}")
print(f"  Training sequences   : {len(X)}")
print(f"  Sequence length      : {SEQ_LENGTH}")
print(f"\n  Next step: python 02_train_model.py")
print("=" * 60)
