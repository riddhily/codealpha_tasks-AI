"""
04_full_pipeline.py
===================
TASK 3 — Full End-to-End Pipeline

Runs all three steps sequentially:
  1. MIDI collection & preprocessing
  2. LSTM model training
  3. Music generation & MIDI export

Usage:
    python 04_full_pipeline.py [options]

Options:
    --epochs        Training epochs (default: 50)
    --batch_size    Batch size (default: 64)
    --num_notes     Notes to generate (default: 200)
    --temperature   Sampling temperature (default: 1.0)
    --seq_len       Sequence length (default: 50)
    --midi_dir      Directory for MIDI files (default: data/midi)
"""

import os
import sys
import time
import argparse
import subprocess

# ──────────────────────────────────────────────
# Parse top-level arguments
# ──────────────────────────────────────────────
parser = argparse.ArgumentParser(description="Full music generation pipeline")
parser.add_argument("--midi_dir",    default="data/midi")
parser.add_argument("--epochs",      type=int,   default=50)
parser.add_argument("--batch_size",  type=int,   default=64)
parser.add_argument("--seq_len",     type=int,   default=50)
parser.add_argument("--lstm_units",  type=int,   default=256)
parser.add_argument("--embed_dim",   type=int,   default=64)
parser.add_argument("--num_notes",   type=int,   default=200)
parser.add_argument("--temperature", type=float, default=1.0)
parser.add_argument("--tempo",       type=int,   default=120)
args = parser.parse_args()

PYTHON = sys.executable

def run_step(step_name: str, cmd: list) -> bool:
    """Run a pipeline step and report success/failure."""
    print(f"\n{'='*60}")
    print(f"  🔷 {step_name}")
    print(f"{'='*60}")
    start = time.time()
    result = subprocess.run(cmd)
    elapsed = time.time() - start
    
    if result.returncode != 0:
        print(f"\n❌ Step failed: {step_name}")
        print(f"   Return code: {result.returncode}")
        return False
    
    print(f"\n✅ {step_name} completed in {elapsed:.1f}s")
    return True


def print_banner():
    print("""
╔══════════════════════════════════════════════════════════╗
║          🎵  AI Music Generation — Full Pipeline  🎵     ║
║                        TASK 3                            ║
╠══════════════════════════════════════════════════════════╣
║  Step 1: MIDI Data Collection & Preprocessing            ║
║  Step 2: Train LSTM Neural Network                       ║
║  Step 3: Generate New Music & Export MIDI                ║
╚══════════════════════════════════════════════════════════╝
""")


def check_dependencies() -> bool:
    """Check that required Python packages are installed."""
    packages = {
        "tensorflow": "pip install tensorflow",
        "music21":    "pip install music21",
        "numpy":      "pip install numpy",
        "matplotlib": "pip install matplotlib",
        "mido":       "pip install mido",
    }
    missing = []
    for pkg, install_cmd in packages.items():
        try:
            __import__(pkg)
        except ImportError:
            missing.append((pkg, install_cmd))
    
    if missing:
        print("⚠️  Missing dependencies:")
        for pkg, cmd in missing:
            print(f"   • {pkg}  →  {cmd}")
        print("\n   Quick install all:")
        print(f"   pip install -r requirements.txt")
        return False
    return True


# ──────────────────────────────────────────────
# Main Pipeline
# ──────────────────────────────────────────────
if __name__ == "__main__":
    print_banner()
    total_start = time.time()

    # Check dependencies
    print("🔍 Checking dependencies...")
    if not check_dependencies():
        print("\n❌ Please install missing packages and re-run.")
        sys.exit(1)
    print("   ✅ All dependencies satisfied\n")

    # ── Step 1: Preprocessing ──────────────────
    ok = run_step("STEP 1: Data Collection & Preprocessing", [
        PYTHON, "01_data_preprocessing.py",
        "--midi_dir",  args.midi_dir,
        "--seq_len",   str(args.seq_len),
        "--generate_demo",  # Auto-generate demo MIDI if none found
    ])
    if not ok:
        sys.exit(1)

    # ── Step 2: Training ───────────────────────
    ok = run_step("STEP 2: Train LSTM Music Model", [
        PYTHON, "02_train_model.py",
        "--epochs",       str(args.epochs),
        "--batch_size",   str(args.batch_size),
        "--lstm_units",   str(args.lstm_units),
        "--embedding_dim",str(args.embed_dim),
    ])
    if not ok:
        sys.exit(1)

    # ── Step 3: Generation ─────────────────────
    ok = run_step("STEP 3: Generate Music", [
        PYTHON, "03_generate_music.py",
        "--num_notes",   str(args.num_notes),
        "--temperature", str(args.temperature),
        "--tempo",       str(args.tempo),
    ])
    if not ok:
        sys.exit(1)

    # ── Final Summary ──────────────────────────
    total_time = time.time() - total_start
    minutes = int(total_time // 60)
    seconds = int(total_time % 60)

    print(f"""
╔══════════════════════════════════════════════════════════╗
║              🎉  Pipeline Complete!                       ║
╠══════════════════════════════════════════════════════════╣
║  Total time: {minutes}m {seconds:02d}s{' ' * (38 - len(str(minutes)) - len(str(seconds)))}║
║                                                          ║
║  Generated files in output/:                             ║
║  • generated_music_*.mid  ← Your AI-composed music!      ║
║                                                          ║
║  Analysis plots in data/:                                ║
║  • note_distribution.png                                 ║
║  • training_history.png                                  ║
║                                                          ║
║  Model checkpoints in models/:                           ║
║  • best_model.keras                                      ║
╚══════════════════════════════════════════════════════════╝
""")
