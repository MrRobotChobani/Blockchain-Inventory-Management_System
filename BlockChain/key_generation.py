# This script generates RSA key pairs for different inventories based on given parameters.
# It stores the keys in files and provides a function to load them back.

import os # Importing os for file operations and avoid cross-platform issues
import ast # Importing ast for safe evaluation of strings to Python objects
from crypto_utils import generate_keys

BASE = os.path.dirname(os.path.abspath(__file__))

# This function generates RSA key pairs for different inventories based on given parameters.
def generate_and_store_keys(node_id, taskNum, output_directory, input_directory = "list_of_keys",):
    """Generates RSA key pairs for each inventory and stores them in files."""

    output_directory = os.path.join(BASE, output_directory)
    input_directory = os.path.join(BASE, input_directory)

    # Create the directory if it doesn't exist
    if not os.path.exists(output_directory):
        os.makedirs(output_directory)
        print(f"Directory '{output_directory}' created.")

    # Extract parameters from input_directory
    params = {}
    param_file = os.path.join(input_directory, f"{taskNum}_{node_id}_params.txt")
    print(f"Loading parameters from {param_file}")
    with open(param_file, "r") as file:
        params = ast.literal_eval(file.read())
    print(f"Loading parameters from {param_file}")

    #Generate keys for node inventory
    print(f"Generating keys for Inventory {node_id}")
    p, q, e = params["p"], params["q"], params["e"]
    public_key, private_key = generate_keys(p, q, e)  # Use generate_keys

    #Prepare key file directory
    public_key_file = os.path.join(output_directory, f"public_{node_id}.pem")
    private_key_file = os.path.join(output_directory, f"private_{node_id}.pem")

    #Store the keys in files
    # The public key is stored in a file named "public_<inventory_id>.pem"
    with open(public_key_file, "w") as pub_file:
        pub_file.write(f"Public Key (e, n): {public_key}\n")
    print(f"Public key stored in {public_key_file}")
    # The private key is stored in a file named "private_<inventory_id>.pem"
    with open(private_key_file, "w") as priv_file:
        priv_file.write(f"Private Key (d, n): {private_key}\n")
    print(f"Private key stored in {private_key_file}")
    print("-" * 10,"\n")

    return public_key, private_key

#Function to load keys from files
def load_keys_from_files(inventory_id, directory="keys"):
    """Loads public and private keys for a specific inventory from files.

    Returns:
        tuple: (public_key, private_key) or (None, None) if files not found.
    """
    # Initialize keys
    public_key = None
    private_key = None
    
    # Prepare key file directory
    public_key_file = os.path.join(BASE, directory, f"public_{inventory_id}.pem")
    private_key_file = os.path.join(BASE, directory, f"private_{inventory_id}.pem")

    try:
        # Read the public key file
        with open(public_key_file, "r") as pub_file:
            public_key_str = pub_file.read().strip().split(": ")[1]
            public_key = ast.literal_eval(public_key_str)
            
        # Read the private key file
        with open(private_key_file, "r") as priv_file:
            private_key_str = priv_file.read().strip().split(": ")[1]
            private_key = ast.literal_eval(private_key_str)

        return public_key, private_key

    except FileNotFoundError:
        print(
            f"Key files not found for Inventory {inventory_id}. Please generate keys first."
        )
        return None, None