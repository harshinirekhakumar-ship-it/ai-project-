from pathlib import Path
import os
from extractor import extract_details
from matcher import match_all
from notifications import notify_owner
from utils import read_reports, write_csv, write_summary, make_output

BASE = Path(__file__).resolve().parent

def load_environment():
    try:
        from dotenv import load_dotenv
        load_dotenv(BASE / ".env")
    except ImportError:
        pass

def main():
    load_environment()
    lost_raw = read_reports(BASE / "lost.csv", is_lost=True)
    found_raw = read_reports(BASE / "found.csv")

    print(f"Loaded {len(lost_raw)} lost reports and {len(found_raw)} found reports.")
    print("Extracting details (OpenAI AI if configured; local fallback otherwise)...")
    lost, found = [], []
    for row in lost_raw:
        lost.append({**row, "details": extract_details(row["report"])})
    for row in found_raw:
        found.append({**row, "details": extract_details(row["report"])})

    matches, no_match, unclaimed, summary = match_all(lost, found)
    write_csv(BASE / "matches.csv", matches,
              ["lost_id","found_id","owner_name","owner_email","score","level",
               "reasons","lost_summary","found_summary","status","double_claim"])
    write_csv(BASE / "no_match.csv", no_match,
              ["lost_id","date","report","reason"])
    write_csv(BASE / "unclaimed.csv", unclaimed,
              ["found_id","date","report"])
    write_summary(BASE / "summary.txt", summary)
    (BASE / "output.txt").write_text(
        make_output(matches, no_match, unclaimed, summary), encoding="utf-8")

    notifications = []
    if matches:
        print("\nPossible matches:")
        for row in matches:
            print(f"  {row['lost_id']} -> {row['found_id']} | "
                  f"{row['level']} ({row['score']}/5) | {row['reasons']}")
        choice = input("\nNotify owners about possible matches? (yes/no): ").strip().lower()
        if choice == "yes":
            for row in matches:
                try:
                    message = notify_owner(row)
                except Exception as exc:
                    message = f"Notification failed for {row['lost_id']}: {exc}"
                notifications.append(message)
                print(message)
    else:
        print("No possible matches were found.")

    (BASE / "notifications.txt").write_text(
        "OWNER NOTIFICATION LOG\n\n" +
        ("\n".join(notifications) if notifications else
         "No notifications sent. Run the program and choose yes to prepare notifications."),
        encoding="utf-8")

    print("\nFinished. Created/updated:")
    print("matches.csv, no_match.csv, unclaimed.csv, summary.txt, output.txt, notifications.txt")
    print("Reminder: a suggested match is not proof of ownership.")

if __name__ == "__main__":
    main()
