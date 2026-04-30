# utils/validators.py
# Input validation functions used as gatekeepers before data enters the model,
# signal processing pipeline, AI agent, or API routes.
# Every public function returns a bool and logs a warning on failure — callers
# decide whether to raise, skip, or fall back.

from typing import Any, Dict

from src.utils.config import MODEL_INPUT_SHAPE, CLASS_NAMES, MIN_FREQ, MAX_FREQ
from src.utils.logger import get_logger

logger = get_logger(__name__)

# Required fields for an alert payload (used by the alerting module)
_REQUIRED_ALERT_FIELDS = {"timestamp", "class_name", "confidence", "frequency"}


# ---------------------------------------------------------------------------
# Image / spectrogram
# ---------------------------------------------------------------------------

def validate_image_shape(image: Any) -> bool:
    """
    Check that a spectrogram image has the expected shape (224, 224, 3).

    Called by predict.py before passing data to the CNN/ViT ensemble to
    prevent cryptic shape-mismatch errors inside the model.

    Args:
        image: NumPy array or any object with a .shape attribute.

    Returns:
        True if shape matches MODEL_INPUT_SHAPE, False otherwise.
    """
    try:
        if not hasattr(image, "shape"):
            logger.warning("validate_image_shape: object has no 'shape' attribute.")
            return False
        if image.shape != MODEL_INPUT_SHAPE:
            logger.warning(
                f"Invalid image shape: expected {MODEL_INPUT_SHAPE}, got {image.shape}"
            )
            return False
        return True
    except Exception as e:
        logger.error(f"validate_image_shape error: {e}")
        return False


# ---------------------------------------------------------------------------
# Classification output
# ---------------------------------------------------------------------------

def validate_class_name(class_name: str) -> bool:
    """
    Confirm that a class name is one of the three supported labels.

    Supported values: "Normal", "Jamming", "Drone".

    Args:
        class_name: Label to validate.

    Returns:
        True if valid, False otherwise.
    """
    if class_name not in CLASS_NAMES:
        logger.warning(
            f"Invalid class name: '{class_name}'. Expected one of {CLASS_NAMES}"
        )
        return False
    return True


# ---------------------------------------------------------------------------
# Signal frequency
# ---------------------------------------------------------------------------

def validate_frequency_range(freq: float) -> bool:
    """
    Verify that a frequency value falls within the configured operational range.

    Bounds are read from config.py (MIN_FREQ / MAX_FREQ) so they stay in sync
    with the RTL-SDR sample rate without touching this file.

    Args:
        freq: Frequency in Hz.

    Returns:
        True if MIN_FREQ <= freq <= MAX_FREQ, False otherwise.
    """
    if not (MIN_FREQ <= freq <= MAX_FREQ):
        logger.warning(
            f"Frequency {freq} Hz out of range [{MIN_FREQ}, {MAX_FREQ}]"
        )
        return False
    return True


# ---------------------------------------------------------------------------
# Alert payload
# ---------------------------------------------------------------------------

def validate_alert_payload(payload: Dict[str, Any]) -> bool:
    """
    Validate an alert dict before it is sent via email / WhatsApp / audio.

    Required fields:
        - timestamp  (str)
        - class_name (str)  — must pass validate_class_name
        - confidence (float) — must be in [0.0, 1.0]
        - frequency  (float) — must pass validate_frequency_range

    Args:
        payload: Alert data dictionary.

    Returns:
        True if all fields are present and valid, False otherwise.
    """
    # 1. Check required fields exist
    missing = _REQUIRED_ALERT_FIELDS - payload.keys()
    if missing:
        logger.warning(f"Alert payload missing fields: {missing}")
        return False

    # 2. Validate confidence score
    confidence = payload.get("confidence")
    if not isinstance(confidence, (int, float)) or not (0.0 <= confidence <= 1.0):
        logger.warning(f"Invalid confidence value: {confidence}. Must be float in [0.0, 1.0].")
        return False

    # 3. Validate class name
    if not validate_class_name(payload.get("class_name", "")):
        return False

    # 4. Validate frequency
    if not validate_frequency_range(float(payload.get("frequency", -1))):
        return False

    return True


# ---------------------------------------------------------------------------
# API request
# ---------------------------------------------------------------------------

def validate_api_request(data: Dict[str, Any], required_keys: list) -> bool:
    """
    Ensure an incoming API request body contains all expected keys.

    Args:
        data:          Parsed request body (dict).
        required_keys: List of mandatory key names.

    Returns:
        True if all keys are present, False otherwise.
    """
    missing = [k for k in required_keys if k not in data]
    if missing:
        logger.warning(f"API request missing keys: {missing}")
        return False
    return True
