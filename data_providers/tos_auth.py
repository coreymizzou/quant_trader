import os, json, time
from dataclasses import dataclass

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

@dataclass
class TOSCreds:
    client_id: str
    redirect_uri: str
    token_path: str

def load_creds() -> TOSCreds:
    client_id = os.getenv("TOS_CLIENT_ID", "YOUR_TD_CLIENT_ID@AMER.OAUTHAP")
    redirect_uri = os.getenv("TOS_REDIRECT_URI", "https://localhost")
    token_path = os.getenv("TOS_TOKEN_PATH", "/mnt/data/quant_trader/.secrets/tos_token.json")
    os.makedirs(os.path.dirname(token_path), exist_ok=True)
    return TOSCreds(client_id, redirect_uri, token_path)

def get_access_token() -> str:
    creds = load_creds()
    if os.path.exists(creds.token_path):
        with open(creds.token_path, "r") as f:
            token = json.load(f)
        if token.get("expires_at", 0) > time.time() + 60:
            return token["access_token"]
    raise RuntimeError("No valid TOS access token found. Complete OAuth and cache token at TOS_TOKEN_PATH.")
