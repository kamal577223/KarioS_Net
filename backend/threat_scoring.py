def calculate_score(event: dict) -> dict[str, object]:
    score = 10
    command = str(event.get("command", "")).lower()
    severity = str(event.get("severity", "")).lower()

    if severity == "high":
        score += 50
    elif severity == "medium":
        score += 25
    else:
        score += 5

    if event.get("failed_logins", 0) > 5:
        score += 20

    if "rm -rf" in command or command == "rm":
        score += 30
    elif "wget" in command or "curl" in command:
        score += 15
    elif "nmap" in command or "scan" in command:
        score += 10

    score = min(100, max(0, score))
    if score <= 30:
        level = "Low"
    elif score <= 70:
        level = "Medium"
    else:
        level = "High"

    return {"threat_score": score, "threat_level": level}
