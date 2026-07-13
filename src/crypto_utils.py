from Crypto.Cipher import AES
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP
from Crypto.Hash import SHA256
import os

def generate_aes_key() -> bytes:
    return os.urandom(16)  # AES-128 (16 bytes)

def encrypt_aes(plaintext: bytes, key: bytes) -> dict:
    cipher = AES.new(key, AES.MODE_GCM)
    ciphertext, tag = cipher.encrypt_and_digest(plaintext)
    return {"ciphertext": ciphertext, "nonce": cipher.nonce, "tag": tag}

def decrypt_aes(encrypted: dict, key: bytes) -> bytes:
    cipher = AES.new(key, AES.MODE_GCM, nonce=encrypted["nonce"])
    return cipher.decrypt_and_verify(encrypted["ciphertext"], encrypted["tag"])

def generate_rsa_keypair():
    key = RSA.generate(2048)
    return key, key.publickey()

def rsa_encrypt(plaintext: bytes, public_key) -> bytes:
    cipher = PKCS1_OAEP.new(public_key, hashAlgo=SHA256)
    return cipher.encrypt(plaintext)

def rsa_decrypt(ciphertext: bytes, private_key) -> bytes:
    cipher = PKCS1_OAEP.new(private_key, hashAlgo=SHA256)
    return cipher.decrypt(ciphertext)