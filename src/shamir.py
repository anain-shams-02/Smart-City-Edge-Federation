from Crypto.Protocol.SecretSharing import Shamir

def split_secret(secret: bytes, threshold: int, num_shares: int):
    secret_int = int.from_bytes(secret, byteorder='big')
    shares_raw = Shamir.split(threshold, num_shares, secret_int)
    shares = []
    for idx, val in shares_raw:
        if isinstance(val, bytes):
            val_int = int.from_bytes(val, byteorder='big')
        else:
            val_int = int(val)
        shares.append((idx, val_int))
    return shares

def reconstruct_secret(shares, secret_length=16):
    shares_int = []
    for idx, val in shares:
        if isinstance(val, bytes):
            val_int = int.from_bytes(val, byteorder='big')
        else:
            val_int = int(val)
        shares_int.append((idx, val_int))
    
    secret_result = Shamir.combine(shares_int)
    
    if isinstance(secret_result, bytes):
        return secret_result
    else:
        return secret_result.to_bytes(secret_length, byteorder='big')