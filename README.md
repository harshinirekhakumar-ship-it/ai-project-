# AI Campus Lost & Found Matcher

This package combines the two uploaded Lost & Found Matcher projects into one modular Python project.

## Included files
- `main.py` — runs the full project workflow.
- `extractor.py` — extracts item, colour, brand, place and short summary. Uses OpenAI when configured; otherwise uses local keyword extraction.
- `matcher.py` — validates eligible pairs, applies the score rules, ranks suggestions and flags double claims.
- `notifications.py` — prepares owner notifications and can send real email when SMTP is configured.
- `utils.py` — reads input CSVs and writes output reports.
- `lost.csv` — merged lost-report sample data from both uploaded projects, with owner name/email columns.
- `found.csv` — merged found-report sample data from both uploaded projects.
- `matches.csv` — generated suggested matches.
- `no_match.csv` — lost reports without a suggested match.
- `unclaimed.csv` — found reports without a suggested match.
- `summary.txt`, `output.txt`, `notifications.txt` — generated run summaries and notification log.
- `eval_harness.py` — basic matching-rule tests.
- `requirements.txt`, `.env.example`, `.gitignore` — setup and project configuration.

## Run in VS Code
1. Extract the ZIP file.
2. Open the extracted `AI_Lost_and_Found_Matcher` folder in VS Code.
3. Open Terminal > New Terminal.
4. Optional: create and activate a virtual environment.
   - Windows: `py -m venv .venv` then `.venv\Scripts\activate`
5. Install dependencies: `py -m pip install -r requirements.txt`
6. Copy `.env.example` to `.env`.
7. To use AI extraction, add your own OpenAI API key in `.env`. If no key is configured, the local keyword extractor runs.
8. Run: `py main.py`

## Owner notifications
Each lost report has `owner_name` and `owner_email` columns. After matching, choose `yes` when asked whether to notify owners. Without SMTP settings, the program prints and records the notification only. To send real emails, configure the SMTP fields in `.env` with an email account you are authorized to use. Use an app password if your provider requires one. Never commit `.env` or share credentials.

The email says that a possible match has been found; it does not claim that ownership is proven. The claimant must contact the campus help desk for verification.

## Matching rules
- Same item category is required; `other` is not automatically matched.
- Reports more than 30 days apart are rejected.
- Different explicitly stated colours or brands reject a pair.
- Same colour = 2 points; same brand = 2 points; same place = 1 point.
- Score 3 or more = Likely; score 1–2 = Possible; score 0 is not suggested.
- Found items suggested for multiple lost reports are flagged for human review.
- The system never decides ownership or automatically hands over an item.

## Test
Run `py eval_harness.py` to test core matching rules.

## Important note about sample data
The owner names and `example.com` email addresses in `lost.csv` are demonstration placeholders. Replace them with test contacts you are authorized to use before attempting real email delivery. The merged dataset may contain similar reports from both source projects, so inspect suggested matches and use the help desk's independent ownership check.
