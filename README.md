# Federated Key Management (Threshold Cryptography)

A small demo that splits a secret using Shamir’s Secret Sharing, distributes shares to KeyNodes running on EC2, and reconstructs the secret from any 3 shares.

## Quickstart
```bash
python -m venv venv
# macOS/Linux:
source venv/bin/activate
# Windows:
# venv\Scripts\activate

pip install -r requirements.txt

# Discover/update node endpoints
python update_nodes.py

# Split and distribute shares to nodes
python split_key.py

# Reconstruct from active nodes (needs ≥3 shares)
python reconstruct_key.py
