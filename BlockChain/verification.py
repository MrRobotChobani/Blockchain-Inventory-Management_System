# This file is part of the Inventory Management System (IMS) project.
# It is used to verify the signature of records signed by different inventories.

from key_generation import load_keys_from_files # Import the function to load keys
from crypto_utils import verify_signature  # Import the function to verify signatures


def verify_record_signature(record, signature, proposing_id, keys_directory="keys"):
    """Verifies the signature of a record using the specified inventory's public key."""

    # Load the public key for the verifier
    proposing_public_key = load_keys_from_files(proposing_id, keys_directory)[0]

    # Check if the public key was loaded successfully
    if proposing_public_key is None:
        raise ValueError(f"Failed to load public key for inventory {proposing_id}.")

    # Verify the signature
    is_verified, hashed, hashed_from_signature = verify_signature(proposing_public_key, record, signature)
    return is_verified, hashed, hashed_from_signature, proposing_public_key