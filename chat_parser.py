
import re
from collections import Counter


def parse_whatsapp_chat(chat_text, business_owner_name):

    pattern = re.compile(
        r"^(\d{1,2}/\d{1,2}/\d{4}),\s+"
        r"(\d{1,2}:\d{2})\s+-\s+"
        r"([^:]+):\s?(.*)$"
    )

    messages = []
    current_message = None

    for line in chat_text.splitlines():

        match = pattern.match(line)

        if match:
            if current_message:
                messages.append(current_message)

            date, time, sender, message = match.groups()

            current_message = {
                "date": date,
                "time": time,
                "sender": sender.strip(),
                "message": message.strip()
            }

        elif current_message and line.strip():
            current_message["message"] += "\n" + line.strip()

    if current_message:
        messages.append(current_message)

    owner = business_owner_name.strip().casefold()

    for msg in messages:
        msg["is_business_owner"] = (
            msg["sender"].casefold() == owner
        )

    return messages


def detect_missed_leads(messages):

    customer_status = {}
    active_customer = None

    for msg in messages:

        sender = msg["sender"]
        message = msg["message"].lower()

        if not msg["is_business_owner"]:

            active_customer = sender

            if sender not in customer_status:
                customer_status[sender] = {
                    "last_message": message,
                    "status": "Missed Lead"
                }

            customer_status[sender]["last_message"] = msg["message"]

            if any(word in message for word in [
                "shukriya", "thanks", "thank you",
                "perfect", "not interested"
            ]):
                customer_status[sender]["status"] = "Closed"

            elif "pooch kar bata deta hun" in message:
                customer_status[sender]["status"] = "Waiting for Customer"

            else:
                customer_status[sender]["status"] = "Missed Lead"

        else:

            if active_customer in customer_status:
                customer_status[active_customer]["status"] = "Replied"

    return customer_status


def generate_lead_summary(customer_status):

    return dict(Counter(
        details["status"]
        for details in customer_status.values()
    ))
