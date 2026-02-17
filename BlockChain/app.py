# This is a Flask application that serves as a simple inventory management system.
# It allows different inventory nodes to submit records, sign them, and reach consensus using a Proof of Authority (PoA) mechanism.
# The application uses Flask for the web framework and includes routes for submitting records and rendering an HTML form.
# The application also includes functions for generating and storing keys, signing records, sending records for voting, and verifying signatures.

from flask import Flask, render_template_string, request, jsonify
import os # Import os for file operations and avoid cross-platform issues
import logging # Import logging for logging messages
from io import StringIO # Import StringIO for capturing log output
import webbrowser

from crypto_utils import hash_message
from key_generation import generate_and_store_keys
from signature import sign_record
from verification import verify_record_signature
from proof_of_authority import send_record_for_vote, is_consensus_reached
from record_store import store_record, search_record
from harn_keygen import generate_parameter_g, generate_parameter_t, generate_common_t, generate_parameter_s, generate_common_s, load_key
from PKG_consensus import validate_data_from_inventories
from PKG_enc_dec import encrypt_message, decrypt_message
from query_verification import calculate_s_pow_PK, calculate_i_t, verification


# --- Configuration ---
INVENTORY_NODES = ["A", "B", "C", "D"]
TASK3 = ["PKG", "Officer"]
NODE_PORT = 5000

print("Starting Flask server...")
print(f"Open browswer and go to 127.0.0.1:{NODE_PORT} to access the application.")

app = Flask(__name__)

# OS file path manipulation
BASE = os.path.dirname(os.path.abspath(__file__))

# Set up logging to capture print statements
log_capture_string = StringIO()
logging.basicConfig(level=logging.INFO, format='%(message)s', stream=log_capture_string)

# --- Routes ---
# Render the HTML form
@app.route("/")
def index():
    with open(os.path.join(BASE, "index.html"), "r") as f:
        return render_template_string(f.read())
    
@app.route("/submit", methods=["POST"])
def submit_record():
    # Clear log capture
    log_capture_string.truncate(0)
    log_capture_string.seek(0)

    # Call the key generation function
    logging.info("---KEY GENERATION---")
    for node_id in INVENTORY_NODES:
        generate_and_store_keys(node_id, "task1", "task1_2_keys")
        logging.info(f"Inventory {node_id} keys generated successfully.")
        logging.info(f"Keys pair stored in {'task1_2_keys'} directory as {node_id}_private.pem and {node_id}_public.pem\n")
    logging.info("Inventory key pair generation successful.\n")

    # Get the form data
    inventory_id = request.form["inventory"]
    item_id = request.form["item"]
    quantity = int(request.form["quantity"])
    price = int(request.form["price"])

    logging.info("---RECEIVING NEW DATA---")
    logging.info(f"Received data from inventory {inventory_id}: (Item id: {item_id}), (Quantity: {quantity:}), (Price: {price:})")

    # Record format: item_id + quantity + price + inventory_id
    record = f"{item_id}{quantity}{price}{inventory_id}"  # Modified record format
    logging.info(f"Record to be signed: {record}\n")

    try:
        # Inventory signs the record
        logging.info(f"---SIGNING RECORD---")
        logging.info("Formula: signature = MD5(record) ^ private_key mod n")
        signature = sign_record(inventory_id, record, "task1_2_keys")
        logging.info(f"Signature generated: {signature} with Inventory {inventory_id}'s secret key")
        logging.info(f"Signature and Record are sent to the other inventories\n")
    except ValueError as e:
        return str(e), 500

    try:
        # Verfy the signature
        logging.info("---VERIFICATION---")
        logging.info("Formula: MD5(record) = signature ^ public_key mod n")
        logging.info("Verification involves comparing the decrypted hash value against MD5 hash of the record attached with the signature.\n")
        for node_id in INVENTORY_NODES:
            if node_id != inventory_id:
                logging.info(f"Inventory {node_id} verfying record with {inventory_id} public key...")
                is_verified, original_hash, decrypted_signature_hash, public_key = verify_record_signature(record, signature, inventory_id, "task1_2_keys")

                logging.info(f"Inventory {node_id} loads {inventory_id}'s public key: {public_key}")
                logging.info(f"Hash is decrypted from the Signature: {decrypted_signature_hash}")
                
                logging.info(f"Record is MD5 hashed, to create a new, original hash: {original_hash}")
                logging.info(f"Check: {decrypted_signature_hash} == {original_hash} → {is_verified}")
                logging.info(f"Return result: {is_verified}\n")
    except ValueError as e:
        return str(e), 500

    #  ---  PoA Consensus  ---
    # Send the record for voting to other nodes
    # Changed the function to send the record for voting
    # to all nodes except the proposing node
    # This ensures that the proposing node is not included in the voting process
    logging.info(f"---CONSENSUS PROTOCOL---")
    logging.info(f"PoA Consensus: Each inventory will vote and agree on the integrity of the record.")
    logging.info(f"PoA consensus will base on the majority principle, which is successful when at least 2 out of 3 agree on the integrity of data.\n")
    votes = send_record_for_vote(record, signature, inventory_id, INVENTORY_NODES, "task1_2_keys")
    for id, vote in votes.items():
        logging.info(f"Vote from Inventory {id}: {vote}\n")
    logging.info(f"Votes received: {votes}\n")

    # Check if consensus is reached
    # Changed the condition to check if the inventory_id is in votes
    # This ensures that the proposing node is not included in the voting process
    if is_consensus_reached(votes, inventory_id):
        # Store the record in all inventories
        logging.info("Consensus reached! Storing record in all inventories.\n")
        logging.info("---STORING RECORD---")
        for node_id in INVENTORY_NODES:  # Store in ALL nodes
            store_record(item_id, quantity, price, inventory_id, node_id)
            logging.info(f"Record stored in Inventory {node_id}: (Item id: {item_id}), (Quantity: {quantity}), (Price: {price}), (Location: {inventory_id})\n")
        log_contents = log_capture_string.getvalue()
        return jsonify(
            {
                "message": "Record submitted and consensus reached.",
                "consensus_result": True,
                "votes": votes,  # Include the votes
                "record": {
                    "item_id": item_id,
                    "quantity": quantity,
                    "price": price,
                    "location": inventory_id,
                },
                "logs": log_contents
            }
        )
    else:
        # Consensus not reached
        logging.info("Consensus not reached. Record rejected.")
        log_contents = log_capture_string.getvalue()
        return jsonify(
            {
                "message": "Consensus not reached. Record rejected.",
                "consensus_result": False,
                "votes": votes,  # Include the votes
                "record": {
                    "item_id": item_id,
                    "quantity": quantity,
                    "price": price,
                    "location": inventory_id,
                },
                "logs": log_contents
            }
        ), 400
    #  ---  End PoA Consensus  ---

# Routing for Procurement Officer Querying
@app.route("/query_form")
def query_form():
    with open(os.path.join(BASE, "query.html"), "r") as f:
        return render_template_string(f.read())

@app.route("/query", methods=["POST"])
def handle_query():
    # Clear log capture
    log_capture_string.truncate(0)
    log_capture_string.seek(0)

    #Key Generation
    logging.info("---KEY GENERATION---")
    # Call the key generation function
    for node_id in TASK3:
        generate_and_store_keys(node_id, "task3", "task3_keys")
        logging.info(f"{node_id} keys generated successfully.")
        logging.info(f"Keys pair stored in {'task3_keys'} directory as {node_id}_private.pem and {node_id}_public.pem\n")

    #Receiving data from Procurement Officer
    logging.info("---RECEIVING DATA---")
    item_id = request.form["item_id"]
    logging.info(f"Procurement Officer requested quantity of Item ID: {item_id}\n")

    # Search for the record in each inventory
    logging.info("---SEARCHING FOR RECORD---")
    inventory_records = {}

    # Iterate through the inventory nodes and search for the record
    # This will search for the record in each inventory node
    # and store the results in the inventory_records dictionary
    for node_id in INVENTORY_NODES:
        record = search_record(item_id, node_id)
        if record:
            id_string = str(record['item_id'])
            quantity_string = str(record['quantity'])
            price_string = str(record['price'])
            location_string = str(record['location'])
            m = f"{id_string}, {quantity_string}, {price_string}, {location_string}"
            inventory_records[node_id] = m
            logging.info(f"Found record in Inventory {node_id}: {inventory_records[node_id]}\n")
        else:
            logging.info(f"Record not found in Inventory {node_id}\n")

    logging.info("Each inventory generates partial signatures and combines their signatures with the Harn identity-based multi-signature algorithm.")

    # Generating g parameters
    logging.info("---GENERATING G PARAMETERS---")
    logging.info("Fomula for g: g = ID ^ (PKG private key) mod (Pkg n)")
    logging.info("Inventory IDs: A: 126, B: 127, C: 128, D: 129\n")
    generate_parameter_g(directory="task3_params")  # Call the function to generate Inventory keys
    logging.info("g parameters generated successfully.\n")

    # Generate t variables
    logging.info("---GENERATING T VARIABLES---")
    # This will generate the t variables for each inventory node
    # and store them in the task3_params directory
    logging.info("Formula for t: t = random_number ^ (PKG public key) mod (PKG n)")
    logging.info("Inventory random numbers: A: 621, B: 721, C: 821, D: 921\n")
    t_values = generate_parameter_t("task3_params")
    for node_id, record in t_values.items():
        logging.info(f"t value for Inventory {node_id}: {record}\n")
    logging.info("t variables generated successfully.\n")

    logging.info("Calculating shared t values (product of all t mod n)")
    shared_t = generate_common_t("task3_params")
    logging.info(f"Shared t value: {shared_t}\n")

    # Generate s variables
    logging.info("---GENERATING S VARIABLES---")

    # Dictionary to store hash of t and m from each inventory
    hash_t_m = {}
    # This will calculate the hash of t and m for each inventory node
    # and store them in the hash_t_m dictionary
    # Iterate through the inventory nodes and calculate the hash
    #Hash algorithm: MD5
    logging.info("MD5 hash algorithm will be used to calculate the hash of t and m\n")
    for node_id, record in inventory_records.items():
        logging.info(f"Calculating hash of t and m for Inventory {node_id}...")
        t_m = str(shared_t) + str(record)
        logging.info(f"t_m for Inventory {node_id}: {t_m}")
        hash_t_m[node_id] = hash_message(str(t_m))
        logging.info(f"Hash of t and m for Inventory {node_id}: {hash_t_m[node_id]}\n")
    logging.info("Hash of t and m for all inventories generated successfully\n")

    # Calculate s param for each inventory
    logging.info("Formula for s: s = g * r ^ hash_t_m mod n")
    s_values = generate_parameter_s(hash_t_m, "task3_params")
    for node_id, record in s_values.items():
        logging.info(f"s value for Inventory {node_id}: {record}\n")
    logging.info("Parameters s generated successfully.\n")

    # Calculate common s
    logging.info("Calculating shared s values (product of all s mod n)")
    shared_s = generate_common_s("task3_params")
    logging.info(f"Shared s value: {shared_s}\n")

    # Each inventory node will construct data {m, t, s} and send it to the PKG
    logging.info("---CONSTRUCTING DATA---")
    data = dict()
    for node_id in INVENTORY_NODES:
        # Construct the data for each inventory node
        data[node_id] = {
            "m": inventory_records[node_id],
            "t": shared_t,
            "s": shared_s,
        }
        logging.info(f"Data for Inventory {node_id}: {data[node_id]}. Sending to PKG...\n")

    # PKG performs consensus on the data received from the inventory nodes
    # This will validate the data from the inventory nodes
    # and return the validated data if consensus is reached
    logging.info("---PKG CONSENSUS---")
    # This will validate the data from the inventory nodes
    # and return the validated data if consensus is reached
    # The validate_data_from_inventories function will check the data from each inventory node
    # and count the occurrences of each data set
    logging.info("PKG will validate the data from the inventory nodes using a majority principle.")
    logging.info("PKG will check if the most common data set appears in at least 3 out of 4 nodes.")
    
    consensus_result, validated_data, max_count = validate_data_from_inventories(data)
    if consensus_result:
        logging.info(f"PKG: Count: {max_count}, validated data: {validated_data}")
        logging.info("PKG: Consensus reached! Validated data accepted.\n")
    else:
        logging.info("PKG: Consensus not reached. Data rejected.")
        return jsonify({"message": "Consensus not reached. Data rejected.\n"}), 400

    # PKG encrypted the data using Officer's public key
    logging.info("---PKG ENCRYPTION---")
    search_result = str(validated_data['m'])
    logging.info(f"Constructed data to be encrypted: {search_result}")
    logging.info("PKG is encrypting the data using Officer's public key...")
    encrypted_data = encrypt_message(search_result)
    logging.info(f"Encrypted data: {encrypted_data} + t and s. Sending to Officer...\n")

    # Officer decrypts the data using its private key
    logging.info("---OFFICER DECRYPTION---")
    logging.info("Officer is receiving the encrypted data and multi-signature...")
    logging.info("Officer decrypts the data using their private key...")
    decrypted_data = decrypt_message(encrypted_data)
    if decrypted_data is None:
        return jsonify({"message": "Decryption failed."}), 500
    logging.info(f"Decrypted data: {decrypted_data}")
    split_data = decrypted_data.split(", ")
    item_id = split_data[0]
    quantity = split_data[1]
    price = split_data[2]
    location = split_data[3]
    logging.info(f"t and s values: {shared_t}, {shared_s}")

    # Officer verifies the multi-signature
    logging.info("Calculating the first part multi-signature")
    logging.info("Formula: s^(PKG public key) mod n")
    first_part = calculate_s_pow_PK(shared_s)
    logging.info(f"First part of multi-signature: {first_part}\n")

    logging.info("Calculating the second part multi-signature")
    logging.info("Formula: (i1 * i2 * i3 * i4) * t ^ Hash(t_m) mod n")
    second_part = calculate_i_t(shared_t, decrypted_data)
    logging.info(f"Second part of multi-signature: {second_part}\n")

    logging.info("Comparing the two results...")
    if verification(first_part, second_part):
        logging.info("Multi-signature verified successfully.")
        verification_status = "Success"
    else:
        logging.info("Multi-signature verification failed.")
        verification_status = "Failed"
        return jsonify({"message": "Multi-signature verification failed."}), 400

    log_contents = log_capture_string.getvalue()
    response_data = {
        "item_id": item_id,
        "quantity": quantity,
        "price": price,
        "location": location,
        "message": "Query successful.",
        "logs": log_contents,
        "verification_status": verification_status
    }

    return jsonify(response_data)

if __name__ == "__main__":
    webbrowser.open("127.0.0.1:{NODE_PORT}", new=2)
    app.run(debug=True, port=NODE_PORT)