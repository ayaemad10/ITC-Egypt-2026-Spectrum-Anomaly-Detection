# utils/encryption.py
# Symmetric encryption and decryption using the Fernet scheme (AES-128-CBC +
# HMAC-SHA256). Used by the database layer to protect sensitive fields at rest
# and by the security module for audit-log integrity.
#
# The master key is generated automatically on first use and stored at
# MASTER_KEY_PATH (defined in config.py). Guard that file — losing it makes
# all encrypted data permanently unreadable.

from pathlib import Path
from cryptography.fernet import Fernet, InvalidToken

from src.utils.config import MASTER_KEY_PATH
from src.utils.logger import get_logger

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Key management
# ---------------------------------------------------------------------------

def _load_or_create_key(key_path: str = MASTER_KEY_PATH) -> bytes:
    """
    Load the master key from disk, or generate and persist a new one.

    The key file is created with its parent directories if they do not exist.
    This function is intentionally private — external callers should use
    get_fernet() or the encrypt/decrypt helpers directly.

    Args:
        key_path: Path to the key file.

    Returns:
        Raw key bytes (URL-safe base64-encoded, 32 bytes decoded).
    """
    path = Path(key_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    if path.exists():
        return path.read_bytes()

    key = Fernet.generate_key()
    path.write_bytes(key)
    logger.info(f"Master key created at: {key_path}")
    return key


def get_fernet(key_path: str = MASTER_KEY_PATH) -> Fernet:
    """
    Return a ready-to-use Fernet instance backed by the master key.

    Args:
        key_path: Override the default key path (useful in tests).

    Returns:
        Initialised Fernet object.
    """
    return Fernet(_load_or_create_key(key_path))


# ---------------------------------------------------------------------------
# String encryption
# ---------------------------------------------------------------------------

def encrypt(data: str, key_path: str = MASTER_KEY_PATH) -> str:
    """
    Encrypt a plaintext string and return the ciphertext as a str.

    The ciphertext includes an HMAC and a timestamp, so each call produces
    a different output even for identical input.

    Args:
        data:     Plaintext string to encrypt.
        key_path: Path to the master key file.

    Returns:
        URL-safe base64-encoded ciphertext string.

    Raises:
        Exception: Re-raises any encryption error after logging it.
    """
    try:
        token = get_fernet(key_path).encrypt(data.encode("utf-8"))
        return token.decode("utf-8")
    except Exception as e:
        logger.error(f"Encryption failed: {e}")
        raise


def decrypt(token: str, key_path: str = MASTER_KEY_PATH) -> str:
    """
    Decrypt a ciphertext string produced by encrypt().

    Args:
        token:    Ciphertext string (URL-safe base64).
        key_path: Path to the master key file.

    Returns:
        Original plaintext string.

    Raises:
        InvalidToken: If the token is malformed or was encrypted with a
                      different key.
    """
    try:
        plain = get_fernet(key_path).decrypt(token.encode("utf-8"))
        return plain.decode("utf-8")
    except InvalidToken:
        logger.error("Decryption failed: invalid token or wrong key.")
        raise
    except Exception as e:
        logger.error(f"Decryption error: {e}")
        raise


# ---------------------------------------------------------------------------
# Bytes encryption (used for binary blobs, e.g. serialised model outputs)
# ---------------------------------------------------------------------------

def encrypt_bytes(data: bytes, key_path: str = MASTER_KEY_PATH) -> bytes:
    """
    Encrypt raw bytes.

    Args:
        data:     Bytes to encrypt.
        key_path: Path to the master key file.

    Returns:
        Encrypted bytes.
    """
    try:
        return get_fernet(key_path).encrypt(data)
    except Exception as e:
        logger.error(f"Bytes encryption failed: {e}")
        raise


def decrypt_bytes(token: bytes, key_path: str = MASTER_KEY_PATH) -> bytes:
    """
    Decrypt bytes produced by encrypt_bytes().

    Args:
        token:    Encrypted bytes.
        key_path: Path to the master key file.

    Returns:
        Original plaintext bytes.

    Raises:
        InvalidToken: If the token is invalid or the key is wrong.
    """
    try:
        return get_fernet(key_path).decrypt(token)
    except InvalidToken:
        logger.error("Bytes decryption failed: invalid token.")
        raise
    except Exception as e:
        logger.error(f"Bytes decryption error: {e}")
        raise
