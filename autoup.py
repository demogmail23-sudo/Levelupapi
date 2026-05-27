import requests

def AuToUpDaTE():
    api_url = "https://auto-update-devil.vercel.app/"
    try:
        resp = requests.get(api_url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        server_url = data["server_url"]
        ob_version = data["latest_release_version"]
        version = data["play_version"] 
        return server_url, ob_version, version
    except Exception as e:
        print(f"Auto-update API failed: {e}")
        server_url = "https://example.com/"
        ob_version = "1.0.0"
        version = "1.0.0"
        return server_url, ob_version, version
