import boto3
from botocore.exceptions import BotoCoreError, ClientError

regions = [
    "ap-south-1",
    "ap-northeast-3",
    "ap-northeast-2",
    "ap-southeast-1",
    "ap-southeast-2",
]

# Use your profile *and* use the session to create clients
session = boto3.Session(profile_name="fkms-personal")

# Fail fast if creds aren’t resolved
creds = session.get_credentials()
if not creds:
    raise SystemExit("No AWS credentials resolved for profile 'fkms-personal'. "
                     "Run: aws sts get-caller-identity --profile fkms-personal")

urls = []

for region in regions:
    try:
        ec2 = session.client("ec2", region_name=region)   # <-- use session
        response = ec2.describe_instances()

        found = False
        for reservation in response.get("Reservations", []):
            for instance in reservation.get("Instances", []):
                state = instance.get("State", {}).get("Name")
                dns = instance.get("PublicDnsName", "")
                if state == "running" and dns:
                    urls.append(f"http://{dns}:5000/get_share")
                    found = True
                    break
            if found:
                break
        if not found:
            urls.append("OFFLINE")
    except (ClientError, BotoCoreError) as e:
        print(f"❌ {region}: {e}")
        urls.append("OFFLINE")

with open("nodes.txt", "w") as f:
    f.write("\n".join(urls) + "\n")

print(f"✅ Updated nodes.txt with {urls.count('OFFLINE')} OFFLINE and {len(urls) - urls.count('OFFLINE')} ACTIVE KeyNodes.")
