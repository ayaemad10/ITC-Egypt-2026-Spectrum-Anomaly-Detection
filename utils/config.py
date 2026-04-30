# utils/config.py
# Centralised project configuration.
# All settings are loaded from environment variables (via .env) or fall back
# to sensible defaults. Every other module imports from here — never hardcode
# paths or parameters elsewhere.

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file if present (no-op in production where env vars are set directly)
load_dotenv()

# ---------------------------------------------------------------------------
# Base paths
# ---------------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent  # Project root

# ---------------------------------------------------------------------------
# AI model
# ---------------------------------------------------------------------------

MODEL_PATH       = os.getenv("MODEL_PATH",       str(BASE_DIR / "models" / "model.pt"))
NORM_PARAMS_PATH = os.getenv("NORM_PARAMS_PATH", str(BASE_DIR / "models" / "norm_params.json"))

# Expected input shape for the CNN/ViT ensemble
MODEL_INPUT_SHAPE = (224, 224, 3)

# Supported signal classes (order must match model output indices)
CLASS_NAMES = ["Normal", "Jamming", "Drone"]

# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------

DB_PATH = os.getenv("DB_PATH", str(BASE_DIR / "data" / "spectrum.db"))

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

LOG_DIR = os.getenv("LOG_DIR", str(BASE_DIR / "logs"))

# ---------------------------------------------------------------------------
# Signal processing (STFT parameters)
# ---------------------------------------------------------------------------

SAMPLE_RATE = int(os.getenv("SAMPLE_RATE", "2048000"))   # RTL-SDR default: 2.048 MHz
STFT_NFFT   = int(os.getenv("STFT_NFFT",  "256"))        # FFT window size
HOP_LENGTH  = int(os.getenv("HOP_LENGTH", "128"))        # Samples between frames
MIN_FREQ    = float(os.getenv("MIN_FREQ",  "0.0"))       # Hz — lower bound for validation
MAX_FREQ    = float(os.getenv("MAX_FREQ",  "1024000.0")) # Hz — upper bound for validation

# ---------------------------------------------------------------------------
# AI agent (Ollama / LLM)
# ---------------------------------------------------------------------------

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama2")
OLLAMA_HOST  = os.getenv("OLLAMA_HOST",  "http://localhost:11434")

# ---------------------------------------------------------------------------
# Alerting
# ---------------------------------------------------------------------------

ALERT_EMAIL      = os.getenv("ALERT_EMAIL",      "")
ALERT_EMAIL_PASS = os.getenv("ALERT_EMAIL_PASS", "")
WHATSAPP_NUMBER  = os.getenv("WHATSAPP_NUMBER",  "")
ALERT_SOUND_PATH = os.getenv("ALERT_SOUND_PATH", str(BASE_DIR / "assets" / "alert.wav"))

# ---------------------------------------------------------------------------
# API server
# ---------------------------------------------------------------------------

API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8000"))

# ---------------------------------------------------------------------------
# Security
# ---------------------------------------------------------------------------

# Path to the Fernet master key used by encryption.py
MASTER_KEY_PATH = os.getenv("MASTER_KEY_PATH", str(BASE_DIR / "security" / "master.key"))

# ---------------------------------------------------------------------------
# Debug
# ---------------------------------------------------------------------------

# Set DEBUG_MODE=true in .env to enable verbose logging across all modules
DEBUG_MODE = os.getenv("DEBUG_MODE", "False").lower() == "true"
