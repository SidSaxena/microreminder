import datetime
import platform
import subprocess
import time

import pync
from PIL import Image
from plyer import notification

from db import Reminder, Session
from llm import match_trigger, parse_reminder
from vision import describe_clipboard, describe_image, grab_screen


def notify(title: str, message: str):
    """Cross-platform notifications: Plyer (Win/Linux), Pync (macOS)."""
    system = platform.system()
    try:
        if system == "Darwin":  # macOS
            pync.notify(message, title=title)
        else:  # Windows / Linux
            notification.notify(
                title=title, message=message, app_name="Sidekick/Nudgie", timeout=5
            )
    except Exception as e:
        print(f"❌ Notification error: {e}")


def add_reminder(user_input: str):
    parsed = parse_reminder(user_input)

    # Ensure tags are stored as a string
    tags = parsed.get("tags", "")
    if isinstance(tags, list):
        tags = ", ".join(tags)

    session = Session()
    reminder = Reminder(
        trigger=parsed["trigger"],
        action=parsed["action"],
        category=parsed.get("category", "general"),
        tags=tags,
    )
    session.add(reminder)
    session.commit()
    session.refresh(reminder)
    session.close()
    return reminder


COOLDOWN_SECONDS = 10  # 10 seconds


def check_trigger(event: str):
    session = Session()
    reminders = session.query(Reminder).filter_by(status="active").all()
    if not reminders:
        session.close()
        return []

    matched_ids = match_trigger(event, reminders)
    results = []
    now = datetime.datetime.utcnow()

    for r in reminders:
        if r.id in matched_ids:
            if (
                not r.last_triggered
                or (now - r.last_triggered).total_seconds() > COOLDOWN_SECONDS
            ):
                r.last_triggered = now
                session.commit()
                print(f"⚡ Reminder: {r.action}")
                notify("Reminder Triggered", f"{r.action} (when {r.trigger})")
                results.append(r.action)
            else:
                print(f"⏳ Reminder '{r.action}' is on cooldown, skipping.")
    session.close()
    return results


def list_reminders():
    """List all active reminders."""
    session = Session()
    reminders = session.query(Reminder).filter_by(status="active").all()
    session.close()
    return reminders


def complete_reminder(reminder_id: int) -> bool:
    """Mark a reminder as completed."""
    session = Session()
    reminder = (
        session.query(Reminder).filter_by(id=reminder_id, status="active").first()
    )
    if not reminder:
        session.close()
        return False
    reminder.status = "completed"
    session.commit()
    session.close()
    return True


def check_image(path: str):
    """Describe an image file and check reminders against description."""
    img = Image.open(path).convert("RGB")
    description = describe_image(img)
    print(f"👁️ Image description: {description}")
    return check_trigger(description)


def check_clipboard():
    """Describe clipboard image and check reminders."""
    description = describe_clipboard()
    print(f"👁️ Clipboard description: {description}")
    return check_trigger(description)


def monitor_screen(interval: int = 5):
    """
    Monitor the screen indefinitely (until Ctrl+C).
    Every `interval` seconds, grab a screenshot,
    describe it with FastVLM, and check reminders.
    """
    print(f"👁️ Monitoring screen every {interval}s... (Press Ctrl+C to stop)")

    try:
        while True:
            img = grab_screen()
            description = describe_image(img)
            print(f"👁️ Screen description: {description}")

            matches = check_trigger(description)
            if not matches:
                print("… no reminders triggered from this screen.")

            time.sleep(interval)

    except KeyboardInterrupt:
        print("\n🛑 Monitoring stopped by user.")
