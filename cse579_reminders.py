#!/usr/bin/env python3
"""
CSE 579 – Daily Quiz Deadline Reminder
Sends a daily WhatsApp message via Twilio summarizing upcoming quiz deadlines.
Credentials are read from environment variables (set as GitHub Secrets).
"""

import os
import sys
from datetime import date
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException

# ── Twilio config ───────────────────────────────────────────────────────────
ACCOUNT_SID = os.environ["TWILIO_ACCOUNT_SID"]
AUTH_TOKEN  = os.environ["TWILIO_AUTH_TOKEN"]
FROM_NUMBER = "whatsapp:+14155238886"
TO_NUMBER   = "whatsapp:+5016730769"

# ── Quiz schedule ───────────────────────────────────────────────────────────
# (label, module_name, recommended_date, hard_deadline)
QUIZZES = [
    ("Quiz 1", "Intro to KRR",               date(2026, 5, 29), date(2026, 6, 21)),
    ("Quiz 2", "First-Order Logic",           date(2026, 6,  7), date(2026, 6, 21)),
    ("Quiz 3", "Theory of ASP",               date(2026, 6, 14), date(2026, 6, 21)),
    ("Quiz 4", "Practice of ASP",             date(2026, 6, 20), date(2026, 6, 21)),
    ("Quiz 5", "Reasoning about Actions",     date(2026, 6, 28), date(2026, 7,  9)),
    ("Quiz 6", "KRR with Uncertainty",        date(2026, 7,  5), date(2026, 7,  9)),
    ("Quiz 7", "Ontology Language",           date(2026, 7,  7), date(2026, 7,  9)),
]


def deadline_tag(days_left: int) -> str:
    if days_left < 0:
        return f"OVERDUE by {-days_left}d ⚠️" 
    if days_left == 0:
        return "DUE TODAY 🚨"
    if days_left == 1:
        return "due TOMORROW ⏰"
    return f"due in {days_left}d"


def build_message(today: date) -> str:
    pending = [(label, mod, rec, dl) for label, mod, rec, dl in QUIZZES if dl >= today]

    if not pending:
        return "🎉 CSE 579: All quizzes are past their deadlines. Course complete!"

    lines = [f"📚 CSE 579 Daily Reminder – {today.strftime('%b %d, %Y')}", ""]

    # Find the next hard deadline
    next_dl = min(dl for _, _, _, dl in pending)
    next_dl_days = (next_dl - today).days
    if next_dl_days == 0:
        banner = f"🚨 DEADLINE TODAY: {next_dl.strftime('%b %d')}"
    elif next_dl_days == 1:
        banner = f"⏰ DEADLINE TOMORROW: {next_dl.strftime('%b %d')}"
    else:
        banner = f"⏳ Next hard deadline: {next_dl.strftime('%b %d')} ({next_dl_days}d away)"
    lines.append(banner)
    lines.append("─" * 32)

    for label, mod, rec, dl in pending:
        days_left = (dl - today).days
        rec_passed = today > rec
        rec_status = "✅ rec date passed" if rec_passed else f"📅 rec: {rec.strftime('%b %d')}"
        tag = deadline_tag(days_left)
        lines.append(f"{label} – {mod}")
        lines.append(f"  {rec_status} | deadline {tag}")

    lines.append("")
    lines.append(f"Total pending: {len(pending)}/7 quizzes")
    return "\n".join(lines)


def main():
    today = date.today()
    body  = build_message(today)

    print("── Message preview ────────────────────────────────────────────")
    print(body)
    print("───────────────────────────────────────────────────────────────")
    print(f"Sending from {FROM_NUMBER} to {TO_NUMBER} ...")

    try:
        client = Client(ACCOUNT_SID, AUTH_TOKEN)
        sms = client.messages.create(
            body=body,
            from_=FROM_NUMBER,
            to=TO_NUMBER,
        )
        print(f"✅ WhatsApp message sent! SID: {sms.sid}  Status: {sms.status}")
    except TwilioRestException as e:
        print(f"❌ Twilio error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
