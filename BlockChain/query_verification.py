from harn_keygen import inventory_ids, load_key
from crypto_utils import hash_message

# This function calculates the first part of the verification
def calculate_s_pow_PK(s):
    """Calculates first part of verfication."""
    # PK is the public key of the PKG
    # The public key is a tuple (e, n)
    e, n = load_key("public", "PKG")

    # Calculate s^PK mod n
    result = pow(s, e, n)
    return result

# This function calculates the second part of the verification
def calculate_i_t(t, m):
    """Calculates second part of verfication."""
    #Calculate hash of t and m
    t_m = str(t) + str(m)
    hash_t_m = hash_message(str(t_m))
    
    n = load_key("private", "PKG")[1]  # Load PKG's private key to get n

    #Calculate a = i1 * i2 * i3 * i4 mod n
    a = 1
    # Iterate through the inventory IDs and multiply them
    for inventory, ID in inventory_ids.items():
        a *= ID
    a = a % n

    #Calculate b = t^hash mod n
    b = pow(t, hash_t_m, n)

    #Calculate result = a * b mod n
    result = (a * b) % n
    return result

# This function compare the two results
def verification(s_pow_PK, i_t):
    """Compares the two results."""
    return s_pow_PK == i_t