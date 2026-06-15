# 🎵 TASK 3: Music Generation with AI

A complete deep learning pipeline for generating music using LSTM neural networks trained on MIDI data.

## Project Structure

```
music_ai/
├── data/
│   └── midi/               # Place your MIDI files here
├── models/                 # Saved model checkpoints
├── output/                 # Generated MIDI & audio files
├── utils/
│   ├── midi_collector.py   # MIDI data collection utilities
│   └── audio_converter.py  # MIDI to audio conversion
├── 01_data_preprocessing.py   # Step 1: Preprocess MIDI data
├── 02_train_model.py          # Step 2: Train LSTM model
├── 03_generate_music.py       # Step 3: Generate new music
├── 04_full_pipeline.py        # Run everything end-to-end
├── requirements.txt
└── README.md
```

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Add MIDI Files
Place `.mid` or `.midi` files in `data/midi/`. 

**Free MIDI sources:**
- https://www.midiworld.com (Classical)
- https://bitmidi.com (Various genres)
- https://freemidi.org (Jazz, Pop, Classical)
- http://www.piano-midi.de (Classical piano)

### 3. Run Full Pipeline
```bash
python 04_full_pipeline.py
```

### Or Run Step by Step
```bash
python 01_data_preprocessing.py   # Parse & preprocess MIDI
python 02_train_model.py          # Train LSTM model
python 03_generate_music.py       # Generate new music
```

## How It Works

### Step 1: Data Collection & Preprocessing
- Parses MIDI files using `music21`
- Extracts note sequences (pitch + duration + offset)
- Encodes notes as integer sequences for training
- Creates sliding window sequences for LSTM input

### Step 2: Model Architecture (LSTM)
```
Input → Embedding → LSTM(256) → Dropout(0.3) 
      → LSTM(256) → Dropout(0.3) → Dense(notes) → Softmax
```

### Step 3: Music Generation
- Seeds model with a random sequence from training data
- Samples next note using temperature-based sampling
- Converts predicted note sequence back to MIDI
- Saves output as `.mid` file

## Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `SEQUENCE_LENGTH` | 50 | Notes looked back for prediction |
| `EPOCHS` | 50 | Training epochs |
| `BATCH_SIZE` | 64 | Training batch size |
| `EMBEDDING_DIM` | 64 | Embedding dimensions |
| `LSTM_UNITS` | 256 | LSTM layer size |
| `TEMPERATURE` | 1.0 | Generation creativity (0.5=conservative, 1.5=creative) |
| `NUM_NOTES` | 200 | Notes to generate |

## Output

Generated files are saved to `output/`:
- `generated_music_TIMESTAMP.mid` — Generated MIDI file
- `training_history.png` — Loss/accuracy plot
- `note_distribution.png` — Dataset analysis plots

## Requirements
- Python 3.8+
- TensorFlow 2.x
- music21
- numpy, matplotlib
