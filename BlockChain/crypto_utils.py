#This module contains the implementation of the RSA algorithm for signing and verifying messages.
# It includes functions for hashing messages, generating keys, signing messages, and verifying signatures.

import hashlib # Importing the hashlib library to use the MD5 hash function

#Hash function
# The hash function is used to create a fixed-size representation of the message.
# In this case, we are using the MD5 hash function.
def hash_message(message):
    """hash the message with MD5, return as integer"""
    hashed = hashlib.md5(message.encode()).hexdigest()
    return int(hashed, 16)

#Key generation
# The key generation function creates a pair of RSA keys (public and private).
def generate_keys(p, q, e):
    """Generate RSA key pairs (public and private)."""
    # n is the modulus for both the public and private keys
    n = p * q
    # phi is the totient of n
    phi = (p - 1) * (q - 1)
    # d is the modular multiplicative inverse of e mod phi, and our private key
    d = pow(e, -1, phi)
    return (e, n), (d, n)

def sign_message(private_key, message):
    """Sign a hashed message with the private key."""
    # The private key is a tuple (d, n)
    d, n = private_key
    # The message is hashed before signing
    hashed = hash_message(message)
    # The signature is created by raising the hash to the power of d mod n
    signature = pow(hashed, d, n)
    return signature

def verify_signature(public_key, message, signature):
    """Verify a signature using the public key."""
    # The public key is a tuple (e, n)
    e, n = public_key
    # The message is hashed before verification
    hashed = hash_message(message)
    # The signature is raised to the power of e mod n to get the original hash
    hashed_from_signature = pow(signature, e, n)
    # Compare the original hash with the hash from the signature
    is_valid = hashed == hashed_from_signature
    return is_valid, hashed, hashed_from_signature