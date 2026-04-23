from datetime import datetime

def mock_lead_capture(name: str, email: str, platform: str) -> dict:
    lead = {
        "id": f"LEAD-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "name": name,
        "email": email,
        "platform": platform,
        "captured_at": datetime.now().isoformat(),
    }
    print("\n" + "="*50)
    print("✅ Lead captured successfully:", name, email, platform)
    print("="*50 + "\n")
    return lead