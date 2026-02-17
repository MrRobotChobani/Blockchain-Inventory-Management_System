# This script is used to sign records with the private key of a specific inventory.

from key_generation import load_keys_from_files # Import the function to load keys
from crypto_utils import sign_message  # Import the function to sign messages


def sign_record(inventory_id, record, keys_directory="keys"):
    """Signs a record with the specified inventory's private key."""

    # Load the private key for the inventory
    signer_private_key = load_keys_from_files(inventory_id, keys_directory)[1]  # Get private key
    print(f"Inventory {inventory_id} private key: {signer_private_key}")

    # Check if the private key was loaded successfully
    if signer_private_key is None:
        raise ValueError(f"Failed to load private key for inventory {inventory_id}.")

    # Sign the record
    signature = sign_message(signer_private_key, record)
    print(f"Inventory {inventory_id} signed the record with signature: {signature}")
    print("-" * 10, "\n")
    return signature