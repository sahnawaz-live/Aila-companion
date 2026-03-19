import hashlib
import hmac
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from apps.core.config import settings


def derive_key(device_id: str, pass_id: str) -> bytes:
    master = settings.MASTER_ENCRYPTION_KEY.encode()
    return hmac.new(master, f"{device_id}:{pass_id}".encode(), hashlib.sha256).digest()


def encrypt_payload(plaintext: str, device_id: str, pass_id: str) -> str:
    key = derive_key(device_id, pass_id)
    nonce = os.urandom(12)
    aesgcm = AESGCM(key)
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode(), None)
    return (nonce + ciphertext).hex()


def decrypt_payload(encrypted_hex: str, device_id: str, pass_id: str) -> str:
    key = derive_key(device_id, pass_id)
    raw = bytes.fromhex(encrypted_hex)
    nonce, ciphertext = raw[:12], raw[12:]
    aesgcm = AESGCM(key)
    return aesgcm.decrypt(nonce, ciphertext, None).decode()
