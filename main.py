import os

os.environ["TOKENIZERS_PARALLELISM"] = "false"

from logic import (
    add_reminder,
    check_clipboard,
    check_image,
    check_trigger,
    complete_reminder,
    list_reminders,
    monitor_screen,
)
from voice import voice_input


def cli():
    print("🧠 LLM + FastVLM Reminder CLI.")
    print("Commands:")
    print("  remind me ...   → add a new reminder")
    print("  list            → show all reminders")
    print("  done <id>       → complete a reminder")
    print("  image <path>    → describe an image file and check triggers")
    print("  clipboard       → describe clipboard image and check triggers")
    print("  monitor [i]     → monitor screen every i seconds until stopped")
    print("  voice           → speak a reminder or event")
    print("  quit            → exit")
    print("-------------------------------------------------------------")

    while True:
        user_input = input("> ").strip()
        if user_input.lower() == "quit":
            break

        # Add reminder
        elif user_input.lower().startswith("remind me"):
            try:
                reminder = add_reminder(user_input)
                print(
                    f"✅ Stored: (id={reminder.id}) '{reminder.action}' "
                    f"when '{reminder.trigger}' (category: {reminder.category})"
                )
            except Exception as e:
                print(f"❌ Error: {e}")

        # List active reminders
        elif user_input.lower() == "list":
            reminders = list_reminders()
            if reminders:
                print("📋 Active Reminders:")
                for r in reminders:
                    print(f"  {r.id}. [{r.category}] {r.action} (when: {r.trigger})")
            else:
                print("📋 No active reminders.")

        # Mark reminder completed
        elif user_input.lower().startswith("done"):
            try:
                _, rid = user_input.split(maxsplit=1)
                rid = int(rid)
                if complete_reminder(rid):
                    print(f"✅ Reminder {rid} marked as completed.")
                else:
                    print(f"❌ Reminder {rid} not found or already completed.")
            except Exception as e:
                print(f"❌ Error: {e}")

        elif user_input.lower() == "voice":
            try:
                text = voice_input(duration=10)  # record 10s of audio
                if not text.strip():
                    print("❌ No speech detected.")
                    continue

                # Let LLM decide if this is a reminder or an event
                if "remind" in text.lower():
                    # Pass full conversational text into LLM parser
                    reminder = add_reminder(text)
                    print(f"✅ Stored from voice: '{reminder.action}' when '{reminder.trigger}'")
                else:
                    # Treat it as a possible trigger event
                    matches = check_trigger(text)
                    if matches:
                        for m in matches:
                            print(f"⚡ Reminder: {m}")
                    else:
                        print("… no reminders triggered from voice input.")

            except Exception as e:
                print(f"❌ Error: {e}")

                
        # Check triggers with an image file
        elif user_input.lower().startswith("image"):
            try:
                _, path = user_input.split(maxsplit=1)
                matches = check_image(path)
                if matches:
                    for m in matches:
                        print(f"⚡ Reminder: {m}")
                else:
                    print("… no reminders triggered from image.")
            except Exception as e:
                print(f"❌ Error: {e}")

        # Check triggers with clipboard image
        elif user_input.lower() == "clipboard":
            try:
                matches = check_clipboard()
                if matches:
                    for m in matches:
                        print(f"⚡ Reminder: {m}")
                else:
                    print("… no reminders triggered from clipboard.")
            except Exception as e:
                print(f"❌ Error: {e}")

            # Monitor screen continuously
        elif user_input.lower().startswith("monitor"):
            try:
                parts = user_input.split()
                interval = int(parts[1]) if len(parts) > 1 else 10
                print(
                    f"👁️ Monitoring screen every {interval}s... (Press Ctrl+C to stop)"
                )
                monitor_screen(interval=interval)
            except Exception as e:
                print(f"❌ Error: {e}")

        # Fallback: treat as a normal event
        else:
            matches = check_trigger(user_input)
            if matches:
                for m in matches:
                    print(f"⚡ Reminder: {m}")
            else:
                print("… no reminders triggered.")


if __name__ == "__main__":
    cli()
