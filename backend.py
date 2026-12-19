from datetime import datetime
from pathlib import Path

from google import genai
from google.genai import types

from chat_parser import (
    detect_missed_leads,
    generate_lead_summary,
    parse_whatsapp_chat,
)
from utils import validate_results

PROMPT_PATH = Path(__file__).resolve().parent / "Prompt.txt"


def prepare_chat_with_parser(chat_text, business_owner_name):
    """Parse WhatsApp chat with Areeba's parser and keep raw text fallback."""
    messages = parse_whatsapp_chat(chat_text, business_owner_name)


    if not messages:
        return chat_text

    customer_status = detect_missed_leads(messages)
    summary = generate_lead_summary(customer_status)

    lines = [
        f"PARSER SUMMARY: {summary}",
        "",
        "DETECTED CUSTOMER STATUSES:",
    ]
    for customer, info in customer_status.items():
        lines.append(
            f"- {customer}: {info['status']} | Last message: {info['last_message']}"
        )

    lines.append("")
    lines.append("PARSED CONVERSATION:")
    for msg in messages:
        lines.append(
            f"[{msg['date']} {msg['time']}] {msg['sender']}: {msg['message']}")

    return "\n".join(lines)


def analyze_chat(chat_text, business_owner_name, business_context, api_key):
    if not api_key:
        raise ValueError("Gemini API key is missing.")

    if not chat_text.strip():
        raise ValueError("Uploaded chat is empty.")

    owner_name = business_owner_name.strip()
    prepared_chat = prepare_chat_with_parser(chat_text, owner_name)

    client = genai.Client(api_key=api_key)
    current_datetime = datetime.now().strftime("%Y-%m-%d %H:%M")

    prompt_template = PROMPT_PATH.read_text(encoding="utf-8")
    business_info = (
        business_context.strip()
        if business_context and business_context.strip()
        else "No business information provided."
    )

    prompt = (
        prompt_template.replace("{business_owner_name}", owner_name)
        .replace("{current_datetime}", current_datetime)
        .replace("{business_context}", business_info)
        .replace("{chat_text}", prepared_chat)
    )

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json", temperature=0.2
            ),
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response.")

        return validate_results(response.text)

    except Exception as error:
        raise RuntimeError(f"AI analysis failed: {error}") from error
