import random
import requests
import subprocess
import sys  # <-- add this line

print("\nUPDATING YOUR ACTIVE NODES.....")
# Run update_nodes.py using the same Python interpreter (from venv)
subprocess.run([sys.executable, "update_nodes.py"], check=True)

# Large prime for modular arithmetic
PRIME = 208351617316091241234326746312124448251235562226470491514186331217050270460481

# List of EC2 node URLs (replace if needed)
with open("nodes.txt") as f:
    NODES_URLS = [line.strip() for line in f if line.strip()]


def eval_polynomial(coeffs, x):
    result = 0
    for i, c in enumerate(coeffs):
        result += c * pow(x, i, PRIME)
    return result % PRIME

def split_secret(secret, threshold, n_shares):
    secret_int = int.from_bytes(secret.encode(), 'big')
    coeffs = [secret_int] + [random.randrange(0, PRIME) for _ in range(threshold - 1)]
    shares = []
    for i in range(1, n_shares + 1):
        x = i
        y = eval_polynomial(coeffs, x)
        shares.append((x, y))
    return shares

# --- MAIN EXECUTION ---

key = "A new secret"  # Example 16-char key
threshold = 3
n_shares = 5

print(f"🔐 Splitting key: {key}\n")
shares = split_secret(key, threshold, n_shares)
# print(f"🔢 Original secret int: {int.from_bytes(key.encode(), 'big')}")

print("\nSENDING KEYS TO SEPARATE NODES.....\n")

for i, (x, y) in enumerate(shares):
    url = NODES_URLS[i].replace("/get_share", "/update_share")  # <-- NEW LINE
    share_str = f"{x}-{y}"

    if "OFFLINE" in url:
        print(f"⏭️ Node {x} is offline. Skipping...\n")
        continue
    try:
        res = requests.post(url, json={"share": share_str}, timeout=5)
        if res.status_code == 200:
            print(f"✅ Sent share {x} to {url}\n")
        else:
            print(f"\n❌ Failed to send share {x} to {url} – Status code: {res.status_code}\n")
    except Exception as e:
        print(f"\n❌ Exception while sending share {x} to {url}: {str(e)}\n")

