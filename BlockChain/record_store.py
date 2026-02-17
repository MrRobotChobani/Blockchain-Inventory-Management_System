# This script stores inventory records in a text file.
# It creates a directory for the records if it doesn't exist,
# and appends new records to the file, including a header if the file is empty.
## It also includes a function to search for a record by item_id.

import os # Importing os for file operations and avoid cross-platform issues

# --- Configuration ---
DATA_DIR = "inventory_record" # Directory to store inventory records
DATA_HEADER = "{:<15}{:<15}{:<15}{:<15}\n".format(
    "Item ID", "Item Qty", "Item Price", "Location"
) # Header for the data file

def store_record(item_id, quantity, price, location, inventory_id):
    """Stores the record in a formatted table in a text file."""
    # BASE directory
    BASE = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(BASE, DATA_DIR)  # Full path to the data directory

    # Check if the directory exists, if not create it
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)

    # Create the file path
    file_path = os.path.join(data_dir, f"inventory_{inventory_id}.txt")
    try:
        # Check if the file exists and if it's empty
        file_exists = os.path.exists(file_path)
        is_empty = not file_exists or os.stat(file_path).st_size == 0

        # Open the file in append mode
        # If the file doesn't exist, create it and write the header
        # If the file exists and is not empty, just append the data
        with open(file_path, "a") as f:
            if is_empty:
                f.write(DATA_HEADER)  # Write header if file is empty
            f.write(
                "{:<15}{:<15}{:<15}{:<15}\n".format(
                    item_id, quantity, price, location
                )
            )  # Formatted data
        print(f"Record stored in {file_path}")
    except Exception as e:
        print(f"Error storing record: {e}")

# Search for a record by item_id
def search_record(item_id, inventory_id):
    """Searches for a record by item_id in the inventory file."""
    #BASE directory
    BASE = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(BASE, DATA_DIR)  # Full path to the data directory
    # Create the file path
    file_path = os.path.join(data_dir, f"inventory_{inventory_id}.txt")
    try:
        #Open the file and read the data
        with open(file_path, "r") as f:
            lines = f.readlines()
            #Iterates through each line in the file
            for line in lines[1:]:  # Skip header
                # Split the line into components
                record_data = line.strip().split()
                # Check if the item_id matches
                if record_data[0] == item_id:
                    return {
                        "item_id": record_data[0],
                        "quantity": record_data[1],
                        "price": record_data[2],
                        "location": record_data[3]
                    }
    except FileNotFoundError:
        print(f"Inventory file not found: {file_path}")
        return None
    return None  # Item not found
