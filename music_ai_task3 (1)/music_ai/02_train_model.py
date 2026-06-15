"""
02_train_model.py
=================
TASK 3 — Step 2: Build & Train LSTM Model

Builds a deep LSTM neural network to learn music patterns
from preprocessed note sequences, then trains and saves it.

Architecture:
    Input → Embedding → LSTM(256) → Dropout(0.3)
          → LSTM(256) → Dropout(0.3) → Dense(vocab) → Softmax

Usage:
    python 02_train_model.py [--epochs 50] [--batch_size 64]
"""

import os
import sys
import json
import argparse
import numpy as np
import matplotlib.pyplot as plt

# ──────────────────────────────────────────────
# Argument parsing
# ──────────────────────────────────────────────
parser = argparse.ArgumentParser(description="Train LSTM music generation model")
parser.add_argument("--data_dir",     default="data",    help="Directory with preprocessed data")
parser.add_argument("--model_dir",    default="models",  help="Directory to save model")
parser.add_argument("--epochs",       type=int, default=50,   help="Training epochs")
parser.add_argument("--batch_size",   type=int, default=64,   help="Batch size")
parser.add_argument("--embedding_dim",type=int, default=64,   help="Embedding dimensions")
parser.add_argument("--lstm_units",   type=int, default=256,  help="LSTM units per layer")
parser.add_argument("--dropout",      type=float, default=0.3, help="Dropout rate")
parser.add_argument("--learning_rate",type=float, default=0.001, help="Adam learning rate")
args = parser.parse_args()

DATA_DIR     = args.data_dir
MODEL_DIR    = args.model_dir
EPOCHS       = args.epochs
BATCH_SIZE   = args.batch_size
EMBED_DIM    = args.embedding_dim
LSTM_UNITS   = args.lstm_units
DROPOUT      = args.dropout
LR           = args.learning_rate

os.makedirs(MODEL_DIR, exist_ok=True)

print("=" * 60)
print("  TASK 3 — Step 2: Train LSTM Music Model")
print("=" * 60)


# ──────────────────────────────────────────────
# 1. Load Preprocessed Data
# ──────────────────────────────────────────────
print("\n📂 Loading preprocessed data...")

required_files = ["X_train.npy", "y_train.npy", "vocab.json"]
for f in required_files:
    path = os.path.join(DATA_DIR, f)
    if not os.path.exists(path):
        print(f"❌ Missing: {path}")
        print("   Run 01_data_preprocessing.py first.")
        sys.exit(1)

X = np.load(os.path.join(DATA_DIR, "X_train.npy"))
y = np.load(os.path.join(DATA_DIR, "y_train.npy"))

with open(os.path.join(DATA_DIR, "vocab.json")) as f:
    vocab_data = json.load(f)

VOCAB_SIZE  = vocab_data["vocab_size"]
SEQ_LENGTH  = vocab_data["seq_length"]

print(f"   X shape     : {X.shape}")
print(f"   y shape     : {y.shape}")
print(f"   Vocab size  : {VOCAB_SIZE}")
print(f"   Seq length  : {SEQ_LENGTH}")


# ──────────────────────────────────────────────
# 2. Build LSTM Model
# ──────────────────────────────────────────────
print("\n🏗️  Building LSTM model...")

try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras import layers, callbacks
except ImportError:
    print("TensorFlow not installed. Run: pip install tensorflow")
    sys.exit(1)

print(f"   TensorFlow version: {tf.__version__}")

# Suppress TF warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

def build_lstm_model(vocab_size: int,
                     seq_length: int,
                     embed_dim: int = 64,
                     lstm_units: int = 256,
                     dropout: float = 0.3,
                     learning_rate: float = 0.001) -> keras.Model:
    """
    Build a two-layer LSTM model for music sequence generation.
    
    Architecture:
        Input(seq_length,) 
        → Embedding(vocab_size, embed_dim)
        → LSTM(lstm_units, return_sequences=True)
        → Dropout(dropout)
        → LSTM(lstm_units, return_sequences=False)
        → Dropout(dropout)
        → Dense(vocab_size, activation='softmax')
    """
    model = keras.Sequential([
        # Embedding layer: learns dense representations for each note token
        layers.Embedding(
            input_dim=vocab_size,
            output_dim=embed_dim,
            input_length=seq_length,
            name="note_embedding"
        ),

        # First LSTM layer: capture short-range patterns
        layers.LSTM(
            lstm_units,
            return_sequences=True,
            name="lstm_1"
        ),
        layers.Dropout(dropout, name="dropout_1"),

        # Second LSTM layer: capture longer-range structure
        layers.LSTM(
            lstm_units,
            return_sequences=False,
            name="lstm_2"
        ),
        layers.Dropout(dropout, name="dropout_2"),

        # Optional: extra dense layer for richer representations
        layers.Dense(lstm_units // 2, activation='relu', name="dense_hidden"),
        layers.Dropout(dropout / 2),

        # Output: probability distribution over vocabulary
        layers.Dense(vocab_size, activation='softmax', name="output")
    ], name="MusicLSTM")

    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=learning_rate),
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )
    return model


model = build_lstm_model(
    vocab_size=VOCAB_SIZE,
    seq_length=SEQ_LENGTH,
    embed_dim=EMBED_DIM,
    lstm_units=LSTM_UNITS,
    dropout=DROPOUT,
    learning_rate=LR,
)

model.summary()
total_params = model.count_params()
print(f"\n   Total parameters: {total_params:,}")


# ──────────────────────────────────────────────
# 3. Setup Training Callbacks
# ──────────────────────────────────────────────
print("\n⚙️  Configuring training callbacks...")

checkpoint_path = os.path.join(MODEL_DIR, "best_model.keras")
history_path    = os.path.join(MODEL_DIR, "training_history.json")

training_callbacks = [
    # Save best model based on validation loss
    callbacks.ModelCheckpoint(
        filepath=checkpoint_path,
        monitor='val_loss',
        save_best_only=True,
        verbose=1,
    ),

    # Stop early if no improvement
    callbacks.EarlyStopping(
        monitor='val_loss',
        patience=10,
        restore_best_weights=True,
        verbose=1,
    ),

    # Reduce LR on plateau
    callbacks.ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.5,
        patience=5,
        min_lr=1e-6,
        verbose=1,
    ),
]

print(f"   ✓ ModelCheckpoint → {checkpoint_path}")
print(f"   ✓ EarlyStopping   (patience=10)")
print(f"   ✓ ReduceLROnPlateau (patience=5)")


# ──────────────────────────────────────────────
# 4. Train the Model
# ──────────────────────────────────────────────
print(f"\n🚀 Training for up to {EPOCHS} epochs (batch_size={BATCH_SIZE})...")
print("   (EarlyStopping may end training sooner)")
print("-" * 60)

history = model.fit(
    X, y,
    epochs=EPOCHS,
    batch_size=BATCH_SIZE,
    validation_split=0.1,
    callbacks=training_callbacks,
    verbose=1,
)

# Save training history
with open(history_path, "w") as f:
    hist_dict = {k: [float(v) for v in vals] for k, vals in history.history.items()}
    json.dump(hist_dict, f, indent=2)
print(f"\n   History saved: {history_path}")

# Save final model (in addition to best checkpoint)
final_model_path = os.path.join(MODEL_DIR, "final_model.keras")
model.save(final_model_path)
print(f"   Final model: {final_model_path}")


# ──────────────────────────────────────────────
# 5. Plot Training History
# ──────────────────────────────────────────────
print("\n📈 Plotting training history...")

hist = history.history
epochs_ran = len(hist['loss'])

fig, axes = plt.subplots(1, 2, figsize=(13, 5))
fig.suptitle("LSTM Music Model — Training History", fontsize=14, fontweight='bold')

# Loss plot
ax1 = axes[0]
ax1.plot(hist['loss'],     label='Train Loss', color='blue',   linewidth=2)
ax1.plot(hist['val_loss'], label='Val Loss',   color='orange', linewidth=2, linestyle='--')
ax1.set_title("Loss")
ax1.set_xlabel("Epoch")
ax1.set_ylabel("Loss")
ax1.legend()
ax1.grid(alpha=0.3)

# Accuracy plot
ax2 = axes[1]
ax2.plot(hist['accuracy'],     label='Train Acc', color='green', linewidth=2)
ax2.plot(hist['val_accuracy'], label='Val Acc',   color='red',   linewidth=2, linestyle='--')
ax2.set_title("Accuracy")
ax2.set_xlabel("Epoch")
ax2.set_ylabel("Accuracy")
ax2.legend()
ax2.grid(alpha=0.3)

plt.tight_layout()
plot_path = os.path.join(DATA_DIR, "training_history.png")
plt.savefig(plot_path, dpi=150, bbox_inches='tight')
plt.close()
print(f"   ✅ Saved: {plot_path}")


# ──────────────────────────────────────────────
# Summary
# ──────────────────────────────────────────────
best_val_loss = min(hist['val_loss'])
best_val_acc  = max(hist['val_accuracy'])

print("\n" + "=" * 60)
print("  ✅ Training Complete!")
print("=" * 60)
print(f"  Epochs trained   : {epochs_ran}")
print(f"  Best val loss    : {best_val_loss:.4f}")
print(f"  Best val acc     : {best_val_acc:.4f}")
print(f"  Model saved      : {checkpoint_path}")
print(f"\n  Next step: python 03_generate_music.py")
print("=" * 60)
