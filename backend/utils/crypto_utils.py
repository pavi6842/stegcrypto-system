import base64
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes

def encrypt_message(message: str, key_base64: str) -> str:
    """
    Encrypts a string message using AES-GCM.
    Returns the base64 encoded ciphertext including nonce and tag.
    """
    try:
        key = base64.b64decode(key_base64)
    except Exception:
        raise ValueError("Invalid base64 key")
        
    if len(key) not in [16, 24, 32]:
        raise ValueError("Key must be 16, 24, or 32 bytes long after decoding")

    message_bytes = message.encode('utf-8')
    
    # AES-GCM
    cipher = AES.new(key, AES.MODE_GCM)
    ciphertext, tag = cipher.encrypt_and_digest(message_bytes)
    
    # Format: [nonce (16 bytes) | tag (16 bytes) | ciphertext]
    result = cipher.nonce + tag + ciphertext
    return base64.b64encode(result).decode('utf-8')

def decrypt_message(encrypted_b64: str, key_base64: str) -> str:
    """
    Decrypts a base64 encoded AES-GCM encrypted string.
    Returns the decrypted plaintext message.
    """
    try:
        key = base64.b64decode(key_base64)
    except Exception:
        raise ValueError("Invalid base64 key")
        
    try:
        data = base64.b64decode(encrypted_b64)
    except Exception:
        raise ValueError("Invalid base64 encrypted data")

    # Nonce is 16 bytes, tag is 16 bytes
    nonce = data[:16]
    tag = data[16:32]
    ciphertext = data[32:]

    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    try:
        decrypted_data = cipher.decrypt_and_verify(ciphertext, tag)
        return decrypted_data.decode('utf-8')
    except ValueError as e:
        raise ValueError("MAC check failed / incorrect key or tampered data") from e

def generate_key() -> str:
    """Generates a random 32-byte AES key and returns it as base64."""
    key = get_random_bytes(32)
    return base64.b64encode(key).decode('utf-8')
