# This script generates RSA key pairs for PKG and Officer, saves them to files,
# and provides a function to load them back. 
# It also generates unique secret keys for each inventory from PKG secret key
# using the RSA algorithm for encryption and decryption.

import os  # Import os for file operations and avoid cross-platform issues
import ast  # Import ast for safe evaluation of strings to Python objects
from crypto_utils import generate_keys  # Import the function to create and load keys
    
BASE = os.path.dirname(os.path.abspath(__file__))

def load_key(key_type, entity_name, directory="task3_keys"):
    """Loads a key (public or private) from a file.

    Args:
        key_type (str): "public" or "private"
        entity_name (str): "PKG" or "Officer"
        directory (str): The directory where the keys are stored.

    Returns:
        tuple: The key (e, n) or (d, n), or None if the file is not found.
    """

    # Construct the file name based on the key type and entity name
    file_name = f"{key_type}_{entity_name}.pem"
    file_path = os.path.join(BASE, directory, file_name)

    try:
        # Open the file and read the key
        with open(file_path, "r") as f:
            key_line = f.read().strip()
            key_value = key_line.split(": ")[1]
            return ast.literal_eval(key_value)  # Use ast.literal_eval
    except FileNotFoundError:
        print(f"Key file not found: {file_path}")
        return None

# Inventory IDs (from List of Keys document)
inventory_ids = {
    "A": 126,
    "B": 127,
    "C": 128,
    "D": 129,
}

#Function to create unique secret keys for each inventory
def generate_parameter_g(directory="task3_params"):
    """Generates unique secret keys for each inventory."""
    directory = os.path.join(BASE, directory)
    # Ensure the directory exists
    if not os.path.exists(directory):
        os.makedirs(directory)
    # Create a file to store unique secret keys
    filename = os.path.join(directory, "parameters_g.txt")
    # Initialize an empty dictionary to store the data
    data_to_write = {}

    # Load PKG's private key
    PKG_secret_key = load_key("private", "PKG")
    print(f"PKG's private key: {PKG_secret_key}")
    d, n = PKG_secret_key
    
    # Generate unique secret keys for each inventory
    for inventory, ID in inventory_ids.items():
        # The secret key is generated using the formula: secret_key = ID^d mod n
        # This ensures that each inventory has a unique secret key
        secret_key = pow(ID, d, n)
        print(f"Secret Key for Inventory {inventory} (ID {ID}): {secret_key}")
        data_to_write[inventory] = secret_key

    # Write the unique secret keys to the file
    with open(filename, "w") as f:
        f.write(str(data_to_write))
    print(f"Unique secret keys written to {filename}")

#Inventory random number (from List Of Keys document)
inventory_random_numbers = {
    "A": 621,
    "B": 721,
    "C": 821,
    "D": 921,
}  

def generate_parameter_t(directory="task3_params"):
    """Generates the parameter t for each inventory."""
    directory = os.path.join(BASE, directory)
    # Ensure the directory exists
    if not os.path.exists(directory):
        os.makedirs(directory)

    # Create a file to store the parameters
    filename = os.path.join(directory, "parameters_t.txt")
    # Initialize an empty dictionary to store the data
    data_to_write = {}

    # Load Officer's public key
    PKG_public_key = load_key("public", "PKG")
    e, n = PKG_public_key

    # Generate the parameter t for each inventory
    for inventory, random_number in inventory_random_numbers.items():
        # The parameter t is generated using the formula: t = random_number^e mod n
        # This ensures that each inventory has a unique parameter t
        t = pow(random_number, e, n)
        print(f"Parameter t for Inventory {inventory}: {t}")
        data_to_write[inventory] = t

    # Write the parameters to the file
    with open(filename, "w") as f:
        f.write(str(data_to_write))
    print(f"Parameters written to {filename}")
    
    return data_to_write

def generate_common_t(directory="task3_params"):
    """Generates a common parameter t for all inventories"""
    # Initialize an empty dictionary to store the parameters
    parameters_t = None
    directory = os.path.join(BASE, directory)
    #Open the directory to extract
    filename = os.path.join(directory, "parameters_t.txt")
    with open(filename, "r") as f:
        parameters_t = ast.literal_eval(f.read())
    
    # Generate the the common t parameter (product of all t mod n)
    n = load_key("private", "PKG")[1]  # Load PKG's private key to get n
    # Calculate the product of all t values
    result = 1
    for inventory, t in parameters_t.items():
        result *= t
    # Take the result modulo n
    result = result % n
    print(f"Common parameter t: {result}")
    print("-" * 10, "\n")
    return result

def generate_parameter_s(hash_t_m:dict, directory="task3_params"):
    """Generate s parameters for each inventory"""
    # Ensure the directory exists
    directory = os.path.join(BASE, directory)
    if not os.path.exists(directory):
        os.makedirs(directory)

    # Create a file to store the parameters
    filename = os.path.join(directory, "parameters_s.txt")
    # Initialize an empty dictionary to store the data
    data_to_write = {}

    parameters_g = None
    #Load g parameter
    extract_file = os.path.join(directory, "parameters_g.txt")
    with open(extract_file, "r") as f:
        parameters_g = ast.literal_eval(f.read())
    
    #Load n value
    n = load_key("private", "PKG")[1]  # Load PKG's private key to get n

    # Generate the parameter s for each inventory
    for inventory_id, hash_value in hash_t_m.items():
        # Since a * b mod n = (a mod n * b mod n) mod n
        # We can calculate g mod n and r^hash mod n separately to avoiding large numbers
        # Calculating g mod n
        g = parameters_g[inventory_id] % n

        # Calculating r^hash mod n
        r = pow(inventory_random_numbers[inventory_id], hash_value, n)

        # Calcualting s = (g * r) mod n
        s = (g * r) % n
        print(f"Parameter s for Inventory {inventory_id}: {s}")
        data_to_write[inventory_id] = s

    # Write the parameters to the file
    with open(filename, "w") as f:
        f.write(str(data_to_write))
    print(f"Parameters written to {filename}")
    
    return data_to_write

#Function to generate common s parameter
def generate_common_s(directory="task3_params"):
    """Generates a common parameter s for all inventories"""
    # Initialize an empty dictionary to store the parameters
    parameters_s = None
    directory = os.path.join(BASE, directory)
    #Open the directory to extract
    filename = os.path.join(directory, "parameters_s.txt")
    with open(filename, "r") as f:
        parameters_s = ast.literal_eval(f.read())
    
    # Generate the the common s parameter (product of all s mod n)
    n = load_key("private", "PKG")[1]  # Load PKG's private key to get n
    # Calculate the product of all s values
    result = 1
    for inventory, s in parameters_s.items():
        result *= s
    # Take the result modulo n
    result = result % n
    return result