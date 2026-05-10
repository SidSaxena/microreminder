import os
import threading
import time

from PIL import Image, ImageDraw
from pystray import Icon, Menu, MenuItem

from logic import (
    add_reminder,
    check_clipboard,
    complete_reminder,
    list_reminders,
    monitor_screen,
)
from voice import voice_input

os.environ["TOKENIZERS_PARALLELISM"] = "false"


def create_icon(size=64):
    """Create a simple in-memory icon (a blue circle)."""
    image = Image.new("RGB", (size, size), "white")
    draw = ImageDraw.Draw(image)
    draw.ellipse((8, 8, size - 8, size - 8), fill="blue")
    return image


# Background monitoring flag
monitoring = False
monitor_thread = None


def start_monitoring(icon, item):
    global monitoring, monitor_thread
    if monitoring:
        return
    monitoring = True

    def run():
        while monitoring:
            monitor_screen(interval=10)  # every 10s, indefinite
            time.sleep(1)

    monitor_thread = threading.Thread(target=run, daemon=True)
    monitor_thread.start()


def stop_monitoring(icon, item):
    global monitoring
    monitoring = False


def add_voice_reminder(icon, item):
    text = voice_input(duration=5)
    if text.lower().startswith("remind me"):
        reminder = add_reminder(text)
        print(f"✅ Stored from voice: '{reminder.action}' when '{reminder.trigger}'")


def list_active_reminders(icon, item):
    reminders = list_reminders()
    if reminders:
        print("📋 Active Reminders:")
        for r in reminders:
            print(f"  {r.id}. [{r.category}] {r.action} (when: {r.trigger})")
    else:
        print("📋 No active reminders.")


def check_clip(icon, item):
    matches = check_clipboard()
    if matches:
        for m in matches:
            print(f"⚡ Reminder: {m}")
    else:
        print("… no reminders triggered from clipboard.")


def quit_app(icon, item):
    global monitoring
    monitoring = False
    icon.stop()


def run_tray():
    icon = Icon(
        "Sidekick/Nudgie",
        create_icon(),
        menu=Menu(
            MenuItem("Start Monitoring", start_monitoring),
            MenuItem("Stop Monitoring", stop_monitoring),
            MenuItem("Voice Reminder", add_voice_reminder),
            MenuItem("Check Clipboard", check_clip),
            MenuItem("List Reminders", list_active_reminders),
            MenuItem("Quit", quit_app),
        ),
    )
    icon.run()


if __name__ == "__main__":
    run_tray()
