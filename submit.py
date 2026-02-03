import json
import hmac
import hashlib
import datetime
import requests
import os
import sys

SIGNING_SECRET = b"hello-there-from-b12"
ENDPOINT = "https://b12.io/apply/submission"

def iso_timestamp():
    return datetime.datetime.utcnow().replace(tzinfo=datetime.timezone.utc).isoformat(timespec="milliseconds")

def build_payload():
    payload = {
        "action_run_link": os.environ["ACTION_RUN_LINK"],
        "email": os.environ["APPLICANT_EMAIL"],
        "name": os.environ["APPLICANT_NAME"],
        "repository_link": os.environ["REPOSITORY_LINK"],
        "resume_link": os.environ["RESUME_LINK"],
        "timestamp": iso_timestamp()
    }

    return payload

def canonical_json(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")

def sign_payload(body_bytes):
    digest = hmac.new(SIGNING_SECRET, body_bytes, hashlib.sha256).hexdigest()
    return f"sha256={digest}"

def main():
    try:
        payload = build_payload()
    except KeyError as e:
        print(f"Missing required environment variable: {e}")
        sys.exit(1)

    body = canonical_json(payload)
    signature = sign_payload(body)

    headers = {
        "Content-Type": "application/json",
        "X-Signature-256": signature
    }

    response = requests.post(ENDPOINT, data=body, headers=headers)

    if response.status_code != 200:
        print(f"Submission failed with status {response.status_code}")
        print(response.text)
        sys.exit(1)

    try:
        result = response.json()
    except Exception:
        print("Invalid JSON response from server")
        print(response.text)
        sys.exit(1)

    if result.get("success"):
        print(result.get("receipt"))
    else:
        print("Submission not successful")
        print(response.text)
        sys.exit(1)

if __name__ == "__main__":
    main()
