#This module implements a consensus algorithm for validating data from multiple inventory nodes.
#The consensus is achieved using a majority principle, where the most common data set is accepted if it appears in at least 3 out of 4 nodes.
#The module includes a function to validate the data and return the validated data if consensus is reached.

def validate_data_from_inventories(data_from_inventories : dict):
    """
    Validates data from inventory nodes using a majority principle.

    Args:
        data_from_inventories (dict): A dictionary where keys are inventory IDs
                                      and values are dictionaries containing 
                                      'inventory_record', 'common_t', and 'common_s'.

    Returns:
        bool: True if consensus is reached, False otherwise.
        dict: The validated data (if consensus is reached), or None.
    """

    # Count occurrences of each data set recieved from inventories
    data_counts = {}
    for node_id, data in data_from_inventories.items():
        data_tuple = tuple(data.items())  # Make the dictionary items hashable
        # Count the occurrences of each data set
        if data_tuple not in data_counts:
            # Initialize the count for this data set
            data_counts[data_tuple] = 0
        # Increment the count for this data set
        # This will count the number of times each data set appears
        data_counts[data_tuple] += 1

    # Find the most common data
    most_common_data = None
    max_count = 0
    # Iterate through the data counts to find the most common data set
    for data_tuple, count in data_counts.items():
        # Check if the current data set has a higher count than the max count
        # If it does, update the most common data and max count
        # This will find the data set with the highest count
        # and store it in most_common_data
        # and the count in max_count
        if count > max_count:
            most_common_data = dict(data_tuple)
            max_count = count
    print(f"Most common data with count: {max_count}")

    # Check if majority is reached
    # If the max count is greater than or equal to 3, consensus is reached
    # This means that at least 3 out of 4 nodes agree on the data set
    # If consensus is reached, return True and the most common data
    # Otherwise, return False and None
    if max_count >= 3:
        return True, most_common_data, max_count
    else:
        return False, None, max_count