# BlockChain Assignment 2

This project implements a simplified blockchain-based inventory management system with RSA digital signatures and a Proof of Authority (PoA) consensus mechanism.

## Collaboration Notice
This project was developed as a university group assignment with a partner.
This repository contains my version of the implementation and is published for portfolio purposes.

## Features

* **RSA Digital Signatures:** Ensures the authenticity and integrity of inventory records.
* **Proof of Authority (PoA) Consensus:** Validates and confirms new records across the network.
* **Simplified Data Storage:** Uses text files to simulate data storage.
* **User Interface:** A basic HTML form for submitting new inventory records and querying.
* **Multi-Signature Query Verification:** Implements Harn's identity-based multi-signature scheme for query verification.
* **Secure Delivery:** Encrypts query responses for secure delivery to the user.

## Task 1: Digital Signature and Verification Implementation
This task focuses on implementing RSA digital signatures to ensure the authenticity and integrity of new inventory records added to the system.

1.  **Key Setup:**
    * RSA key pairs (public and private keys) are generated for each inventory node (A, B, C, and D) using the provided parameters p, q, and e.  These parameters are hardcoded in the `key_generation.py` script.
    * The generated keys are stored in `.pem` files within the `task1_2_keys/` directory.
2.  **Signing:**
    * When a new inventory record is submitted, the inventory node that submitted the record uses its private key to generate a digital signature for the record.
    * The `signature.py` module and the `sign_message` function from `crypto_utils.py` are used to perform the signing process.
3.  **Verification:**
    * Other inventory nodes, upon receiving the signed record, verify the signature using the sender's public key.
    * The `verification.py` module and the `verify_signature` function from `crypto_utils.py` are used for signature verification.
    * Successful verification confirms that the record was indeed signed by the claimed inventory node and that the record has not been tampered with.

## Task 2: Proof of Authority (PoA) Consensus Implementation

The inventory management system employs a simplified Proof of Authority (PoA) consensus mechanism to validate and incorporate new inventory records into the distributed ledger. In this implementation, each inventory node (A, B, C, and D) functions as an authority, responsible for verifying transactions. 

The consensus process is initiated when a new inventory record is submitted through the user interface. This record, after being signed by the submitting inventory node, is then proposed to the other authority nodes for validation.

1.  **Consensus:**
    * The `proof_of_authority.py` module handles the consensus logic.
    * Each receiving node, after verification, casts a vote to approve or reject the record.
    * Consensus is achieved based on a majority rule. Specifically, a record is considered validated and accepted if a majority of the other inventory nodes (excluding the proposer) vote to approve it. With four inventory nodes in the system, this translates to requiring approval from at least two of the three remaining nodes.

Upon reaching consensus, each inventory node stores the new record in its local data store, ensuring consistency across the distributed ledger. 

It's important to note that this PoA implementation is a simplified model. A production-grade PoA system would typically incorporate additional mechanisms for authority selection, revocation, and fault tolerance.

**Reference**

* OpenEthereum. (n.d.). OpenEthereum Documentation - Proof-of-Authority Chains. Openethereum.github.io. https://openethereum.github.io/Proof-of-Authority-Chains

## Task 3: Multi-Signature Query Verification and Secure Delivery

This section describes the implementation of the multi-signature query verification and secure delivery mechanism.

1.  **Key Setup:**
    * The system generates RSA key pairs for the PKG (Parameter Generation Key) and the Procurement Officer.
    * The PKG computes keys for each inventory node using Harn's identity-based multi-signature algorithm.
2.  **User Query Submission:**
    * The Procurement Officer submits a query for a specific item's quantity through the user interface.
3.  **Inventory Verification & Multi-Signature Authentication:**
    * Each inventory node searches its local database for the requested item record.
    * Each inventory node generates a partial signature for the record.
    * The PKG aggregates these partial signatures using Harn's multi-signature scheme.
    * A consensus process is used to ensure all inventory nodes agree on the aggregated signature.
        * **PKG Consensus Protocol:**
            * The PKG receives the partial signatures and relevant data (inventory record, common parameters) from each inventory node.
            * The PKG validates the data by comparing the information received from each inventory node.
            * The PKG uses a majority principle to determine the correct data. If at least 3 out of 4 inventory nodes provide the same data, it is considered valid.
            * If the data is not validated by the majority, the PKG rejects the query and may req
4.  **Response Encryption, Delivery, and Multi-Sign Verification:**
    * The PKG encrypts the query response using the Procurement Officer's public key.
    * The encrypted response and multi-signature parameters are sent to the Procurement Officer.
    * The Procurement Officer decrypts the response using their private key.
    * The Procurement Officer verifies the multi-signature to ensure the response's integrity and authenticity.

## Project Structure

BlockChain/
    app.py             # Main Flask application
    crypto_utils.py    # Cryptographic utility functions (hashing, RSA)
    index.html         # HTML form for record submission
    query.html         # HTML form for querying inventory
    key_generation.py  # RSA key generation (Task 1 & 2)
    harn_keygen.py     # Key generation for Harn Multi-Signature (Task 3)
    proof_of_authority.py # PoA consensus logic (separated from verification)
    PKG_consensus.py   # PKG consensus logic for multi-signatures
    PKG_enc_dec.py     # PKG encryption and decryption
    query_verification.py # Multi-signature verification logic
    record_store.py    # Record storage functions
    signature.py       # RSA signing
    verification.py    # RSA signature verification (moved to its own module)
    
    inventory_record/
        inventory_A.txt
        inventory_B.txt
        inventory_C.txt
        inventory_D.txt

    list_of_keys/       #Contains parameters for key generation
        task1_A_params.txt
        ...
        task3_Officer_params.txt
        task3_PKG_params.txt

    task1_2_keys/      # Directory to store RSA key files (Task 1 & 2)
        private_A.pem
        ...
        public_A.pem
        ...

    task3_keys/        # Directory to store RSA key files (Task 3)
        private_Officer.pem
        private_PKG.pem
        public_Officer.pem
        public_PKG.pem

    task3_params/      # Directory to store parameters for Task 3
        parameters_g.txt
        parameters_s.txt
        parameters_t.txt


## Setup

1.  **Generate RSA Keys:**
    * The script automatically generates RSA key pairs for each inventory (A, B, C, and D) if they don't exist in the `task1_2_keys/` directory.
    * It also generates RSA key pairs for the PKG and Officer in the `task3_keys/` directory.
2.  **Run the Flask Application:**
    * Execute `app.py` to start the Flask server with the command `python3 BlockChain/app.py`.
    * Open browser and type in the URL `127.0.0.1:5000`.

## Functionality

### Task 1 & 2

1.  **Submit a New Inventory Record:**
    * Use the HTML form (`index.html`) to submit a new inventory record, including inventory ID, item ID, quantity, and price.
2.  **Record Signing:**
    * The submitted record is digitally signed by the submitting inventory's private key.
3.  **Consensus Process:**
    * The PoA consensus mechanism is triggered to validate the record.
    * Other inventory nodes verify the signature using the functions in `verification.py`.
    * If consensus is reached (majority of nodes approve), the record is stored.
4.  **Record Storage:**
    * Records are stored in text files, one for each inventory node.

### Task 3

1.  **Query Inventory:**
    * Use the query form (`query.html`) to query the inventory system for the quantity of a specific item.
2.  **Multi-Signature Verification:**
    * The system uses Harn's multi-signature scheme to verify the queried data.
    * Inventory nodes search their records and generate partial signatures.
    * The PKG aggregates the signatures and performs consensus.
3.  **Secure Delivery:**
    * The PKG encrypts the response using the Officer's public key.
    * The Officer decrypts the response and verifies the multi-signature.

## Dependencies

* Flask
* os
* hashlib
* ast
* json

## Notes

* This is a simplified implementation for educational purposes.
* The RSA key parameters are hardcoded.