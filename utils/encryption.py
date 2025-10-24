import time
import os
from Crypto.Cipher import AES, DES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad

def encrypt_aes(data: bytes, key: bytes = None) -> dict:
    key = key or get_random_bytes(32)
    start = time.time()
    cipher = AES.new(key, AES.MODE_CBC)
    ct_bytes = cipher.encrypt(pad(data, AES.block_size))
    encrypt_time = time.time() - start
    return {
        'ciphertext': cipher.iv + ct_bytes,
        'key': key,
        'iv': cipher.iv,
        'time': encrypt_time,
        'size': len(cipher.iv + ct_bytes)
    }

def decrypt_aes(ciphertext: bytes, key: bytes) -> dict:
    iv = ciphertext[:16]
    ct = ciphertext[16:]
    start = time.time()
    cipher = AES.new(key, AES.MODE_CBC, iv)
    pt = unpad(cipher.decrypt(ct), AES.block_size)
    decrypt_time = time.time() - start
    return {'plaintext': pt, 'time': decrypt_time}

def encrypt_des(data: bytes, key: bytes = None) -> dict:
    key = key or get_random_bytes(8)
    start = time.time()
    cipher = DES.new(key, DES.MODE_CBC)
    ct_bytes = cipher.encrypt(pad(data, DES.block_size))
    encrypt_time = time.time() - start
    return {
        'ciphertext': cipher.iv + ct_bytes,
        'key': key,
        'iv': cipher.iv,
        'time': encrypt_time,
        'size': len(cipher.iv + ct_bytes)
    }

def decrypt_des(ciphertext: bytes, key: bytes) -> dict:
    iv = ciphertext[:8]
    ct = ciphertext[8:]
    start = time.time()
    cipher = DES.new(key, DES.MODE_CBC, iv)
    pt = unpad(cipher.decrypt(ct), DES.block_size)
    decrypt_time = time.time() - start
    return {'plaintext': pt, 'time': decrypt_time}

def encrypt_rc4(data: bytes, key: bytes = None) -> dict:
    from Crypto.Cipher import ARC4
    key = key or get_random_bytes(16)
    start = time.time()
    cipher = ARC4.new(key)
    ct_bytes = cipher.encrypt(data)
    encrypt_time = time.time() - start
    return {
        'ciphertext': ct_bytes,
        'key': key,
        'time': encrypt_time,
        'size': len(ct_bytes)
    }

def decrypt_rc4(ciphertext: bytes, key: bytes) -> dict:
    from Crypto.Cipher import ARC4
    start = time.time()
    cipher = ARC4.new(key)
    pt = cipher.decrypt(ciphertext)
    decrypt_time = time.time() - start
    return {'plaintext': pt, 'time': decrypt_time}