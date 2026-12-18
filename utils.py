
import json


def validate_results(raw_response):
    """
    Validate Gemini's response and return
    a clean list of customer results.
    """

    if isinstance(raw_response, str):
        data = json.loads(raw_response)
    else:
        data = raw_response

    if not isinstance(data, list):
        raise ValueError("AI response must be a JSON list.")

    valid_results = []

    for item in data:
        if not isinstance(item, dict):
            continue

        priority = item.get("priority")

        if priority not in ["High", "Medium", "Low"]:
            continue

        required_fields = [
            "customer_name",
            "reason",
            "last_customer_message",
            "follow_up_message"
        ]

        if not all(item.get(field) for field in required_fields):
            continue

        try:
            confidence = float(item.get("confidence_score", 0))
        except (ValueError, TypeError):
            confidence = 0.0

        confidence = max(0.0, min(1.0, confidence))

        valid_results.append({
            "customer_name": str(item["customer_name"]),
            "priority": priority,
            "reason": str(item["reason"]),
            "last_customer_message": str(
                item["last_customer_message"]
            ),
            "follow_up_message": str(
                item["follow_up_message"]
            ),
            "confidence_score": confidence
        })

    return valid_results
