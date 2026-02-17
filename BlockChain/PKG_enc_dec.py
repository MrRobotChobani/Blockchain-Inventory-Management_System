#This module implements the encryption and decryption of messages using RSA algorithm.
# It includes functions to encrypt and decrypt messages using public and private keys.
# It is implemented for PKG system to send data to Officer.
from harn_keygen import load_key
import logging

#This function convert a string to decimal
#Important to turn to turn string to decimal for calculation
def text_to_decimal(text):
    bytes_utf8 = text.encode('utf-8')
    return int.from_bytes(bytes_utf8)

#This function convert a decimal to string
#Important to turn to turn decimal to string to retrieve the original message
def decimal_to_text(decimal_value):
    byte_length = (decimal_value.bit_length() + 7) // 8
    bytes_utf8 = decimal_value.to_bytes(byte_length)
    return bytes_utf8.decode('utf-8')

#This function encrypt a message
def encrypt_message(message):
    """Encrypt the message using the public key."""
    # The public key is a tuple (e, n)
    e, n = load_key("public", "Officer")

    # message needs to be converted to an integer.
    message_int = int.from_bytes(message.encode('utf-8'), 'big')

    # The encrypted message is created by raising the message to the power of e mod n
    encrypted_message = pow(message_int, e, n)
    return encrypted_message


#This function decrypt a message
def decrypt_message(encrypted_message):
    """Decrypt the message using the private key."""
    # The private key is a tuple (d, n)

    d, n = load_key("private", "Officer")
    
    #Encrypted message needs to be converted to an integer.
    # Split the calculation out to avoid overflow
    # a^b mod c = (a mod c) ^ b mod c
    encrypted_message = encrypted_message % n
    # The decrypted message is created by raising the encrypted message to the power of d mod n
    decrypted_message_int = pow(encrypted_message, d, n)

    # Convert the integer back to bytes, then decode to a string.
    byte_length = (decrypted_message_int.bit_length() + 7) // 8
    bytes_utf8 = decrypted_message_int.to_bytes(byte_length, 'big')
    decrypted_message = bytes_utf8.decode('utf-8')
    return decrypted_message

