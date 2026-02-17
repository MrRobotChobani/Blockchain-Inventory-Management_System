# This code is part of a simulation for a Proof of Authority (PoA) consensus algorithm.
# It simulates the process of sending a record for voting among nodes in a distributed system.
# The code includes functions to send records for voting, vote on records, and check if consensus is reached.
# The code also includes error handling and logging for the voting process.

from verification import verify_record_signature  # Import necessary functions

def send_record_for_vote(record, signature, proposing_node, inventory_nodes, keys_directory):
    """Simulates sending the record for voting to other nodes."""

    votes = {}
    # Simulate sending the record to other nodes for voting
    for node_id in inventory_nodes:

        #Iterate through the nodes list, if the node is not the proposing node, send the record for voting
        if node_id != proposing_node:
            vote = vote_record(node_id, record, signature, proposing_node, keys_directory)
            votes[node_id] = vote["vote"]

    return votes


def vote_record(node_id, record, signature, proposing_node, keys_directory):
    """Simulates a node voting on a record."""

    try:
        # Load the public key for the node
        is_verified = verify_record_signature(record, signature, proposing_node, keys_directory)
    except ValueError as e:
        return {"vote": False, "error": str(e)}
    
    if is_verified:
        #Return True if verified
        print(f"Node {node_id} votes YES on record from {proposing_node}\n")
        return {"vote": True}
    else:
        #Retun False if verified
        print(f"Node {node_id} votes NO on record from {proposing_node}\n")
        return {"vote": False}


def is_consensus_reached(votes, proposing_node):
    """Checks if consensus is reached, requiring a majority of OTHER nodes to agree."""

    # Count the number of YES votes
    yes_votes = sum(1 for node, vote in votes.items() if vote and node != proposing_node)
    print(f"Number of yes: {yes_votes}")

    return yes_votes >= 2 # Or return yes_votes >= MAJORITY_THRESHOLD