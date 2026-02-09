import json

# 1. The JSON Data (Structured from your dump)
profile_json = """
{
  "session_info": { "status": "Online", "user_id": "1017", "total_visits": 162061 },
  "unique_identifiers": { "browser_fingerprint": "fp_1435289a", "confidence_score": "100%" },
  "location_data": { "ip_address": "154.161.180.46", "city": "Accra", "country": "Ghana (GH)" },
  "advertiser_profile": { "human_score": "10%", "fraud_risk": "45%", "tech_savvy": true },
  "security_flags": {
    "bot_detection": { "headless_browser": true, "no_user_interaction": true },
    "fraud_factors": { "webrtc_ip_leak": "Flagged (VPN misconfigured)" }
  },
  "browser_environment": {
    "user_agent": "Mozilla/5.0 (Linux; Android 10; K)...",
    "platform_version": "16.0.0"
  },
  "network_details": {
    "local_ips": ["10.184.171.148", "e:3059674514", "e:3092843217"]
  }
}
"""

def scan_for_risks(json_input):
    data = json.loads(json_input)
    risks = []
    warnings = []

    print(f"Analyzing Profile: {data['unique_identifiers']['browser_fingerprint']}...")
    print("-" * 50)

    # --- CHECK 1: FRAUD SCORE ---
    risk_score_str = data['advertiser_profile']['fraud_risk']
    risk_score = int(risk_score_str.strip('%'))
    
    if risk_score > 40:
        risks.append(f"[CRITICAL] Fraud Risk is {risk_score_str} (High probability of being blocked).")
    elif risk_score > 15:
        warnings.append(f"[MEDIUM] Fraud Risk is {risk_score_str}.")

    # --- CHECK 2: BOT DETECTION ---
    bot_flags = data['security_flags']['bot_detection']
    if bot_flags.get('headless_browser'):
        risks.append("[CRITICAL] 'Headless Browser' detected. Sites think you are a bot/scraper.")
    
    if bot_flags.get('no_user_interaction'):
        warnings.append("[MEDIUM] No user interaction detected (mouse/scroll anomalies).")

    # --- CHECK 3: WebRTC LEAK (Privacy Killer) ---
    webrtc_status = data['security_flags']['fraud_factors'].get('webrtc_ip_leak', '')
    if "Flagged" in webrtc_status:
        local_ips = data['network_details']['local_ips']
        risks.append(f"[CRITICAL] WebRTC Leak Active! Real Local IPs exposed: {local_ips}")

    # --- CHECK 4: OS CONSISTENCY ---
    ua = data['browser_environment']['user_agent']
    platform = data['browser_environment']['platform_version']
    # If UA says Android 10 but Platform says 16.0.0, it's a mismatch
    if "Android 10" in ua and "16.0.0" in platform:
        warnings.append(f"[LOW] OS Mismatch detected (UA: Android 10 vs Platform: {platform}).")

    # --- REPORT GENERATION ---
    if risks:
        print("\n🚫 CRITICAL SECURITY RED FLAGS:")
        for r in risks:
            print(f"   {r}")
    else:
        print("\n✅ No Critical Risks Found.")

    if warnings:
        print("\n⚠️  POTENTIAL ISSUES:")
        for w in warnings:
            print(f"   {w}")

    print("-" * 50)
    print(f"RECOMMENDATION: {len(risks)} critical issues need patching.")

# Execute the scan
scan_for_risks(profile_json)
