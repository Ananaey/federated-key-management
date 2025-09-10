import requests
from functools import reduce
import subprocess
import sys  # <-- add this line

print("\nUPDATING YOUR ACTIVE NODES.....")
# Run update_nodes.py using the same Python interpreter (from venv)
subprocess.run([sys.executable, "update_nodes.py"], check=True)

# Large prime (same as in split_key.py)
PRIME = 208351617316091241234326746312124448251235562226470491514186331217050270460481

# Read node URLs
with open("nodes.txt", "r") as f:
    urls = [line.strip() for line in f if line.strip()]

shares = []

print("\nFETCHING KEYS FROM EACH NODE.....")

# Collect shares from at least 3 nodes
for url in urls:
    try:
        res = requests.post(url, timeout=5)
        if res.status_code == 200:
            share_str = res.json()['share']
            x_str, y_str = share_str.split("-")
            shares.append((int(x_str), int(y_str)))
            print(f"\n✅ Got share from {url}")
            print(f"Key Received: : {share_str}\n")
        else:
            print(f"❌ Failed to get share from {url}")
    except Exception as e:
        print(f"❌ Error contacting {url}: {e}")

if len(shares) < 3:
    print("\n❌ Not enough shares to reconstruct the key. Need at least 3.\n")
    exit()

# Lagrange interpolation to recover f(0)
def lagrange_interpolation(x, x_s, y_s, p):
    total = 0
    k = len(x_s)
    for i in range(k):
        xi, yi = x_s[i], y_s[i]
        li = 1
        for j in range(k):
            if i != j:
                xj = x_s[j]
                li *= (x - xj) * pow(xi - xj, -1, p)
                li %= p
        total += yi * li
        total %= p
    return total

x_s, y_s = zip(*shares[:3])
secret_int = lagrange_interpolation(0, x_s, y_s, PRIME)

try:

    # print(f"🔢 Reconstructed secret int: {secret_int}")
    # Convert the recovered integer back to string
    num_bytes = (secret_int.bit_length() + 7) // 8
    recovered_key = secret_int.to_bytes(num_bytes, 'big').decode('utf-8', errors='ignore')  # Or 'replace' instead of 'ignore' for debug

    print(f"\n🔑 Reconstructed Key: {recovered_key}")
except Exception as e:
    print("❌ Failed to decode reconstructed key. Possibly not a valid UTF-8 string.")
    print("🔢 Raw integer:", secret_int)
