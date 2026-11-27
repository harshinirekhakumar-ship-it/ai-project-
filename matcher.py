from datetime import datetime
from collections import defaultdict

MAX_DATE_GAP_DAYS = 30

def parse_date(value):
    try:
        return datetime.strptime(str(value), "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None

def normalize(value):
    return value.strip().casefold() if isinstance(value, str) and value.strip() else None

def score_pair(lost, found):
    """Return (score, reasons, level); rejected pairs return (None, [], reason)."""
    ld, fd = lost.get("details", {}), found.get("details", {})
    lost_item, found_item = normalize(ld.get("item")), normalize(fd.get("item"))

    if not lost_item or not found_item or lost_item == "other" or found_item == "other":
        return None, [], "missing or unsupported item category"
    if lost_item != found_item:
        return None, [], "different item categories"

    lost_date, found_date = parse_date(lost.get("date")), parse_date(found.get("date"))
    if not lost_date or not found_date:
        return None, [], "invalid date"
    if abs((lost_date - found_date).days) > MAX_DATE_GAP_DAYS:
        return None, [], "reports are more than 30 days apart"

    for field in ("colour", "brand"):
        left, right = normalize(ld.get(field)), normalize(fd.get(field))
        if left and right and left != right:
            return None, [], f"conflicting {field}"

    score, reasons = 0, []
    for field, points in (("colour", 2), ("brand", 2), ("place", 1)):
        left, right = normalize(ld.get(field)), normalize(fd.get(field))
        if left and right and left == right:
            score += points
            reasons.append(f"same {field} (+{points})")

    if score == 0:
        return None, [], "zero shared clue score"
    return score, reasons, "likely" if score >= 3 else "possible"

def match_all(lost_reports, found_reports):
    matches, matched_lost, matched_found = [], set(), set()
    claims = defaultdict(list)
    manual_review = []

    for row in lost_reports + found_reports:
        if row.get("details", {}).get("item") == "other":
            manual_review.append({
                "id": row["id"], "date": row["date"], "report": row["report"],
                "record_type": "lost" if row in lost_reports else "found"
            })

    for lost in lost_reports:
        for found in found_reports:
            score, reasons, level = score_pair(lost, found)
            if score is None:
                continue
            row = {
                "lost_id": lost["id"], "found_id": found["id"],
                "owner_name": lost.get("owner_name", ""),
                "owner_email": lost.get("owner_email", ""),
                "score": score, "level": level,
                "reasons": "; ".join(reasons),
                "lost_summary": lost["details"].get("summary", ""),
                "found_summary": found["details"].get("summary", ""),
                "status": "Suggested only - help desk must verify ownership",
                "double_claim": ""
            }
            matches.append(row)
            matched_lost.add(lost["id"])
            matched_found.add(found["id"])
            claims[found["id"]].append(row)

    for found_id, rows in claims.items():
        if len(rows) > 1:
            claim_text = " | ".join(f"{r['lost_id']} score={r['score']}" for r in rows)
            for row in rows:
                row["double_claim"] = "YES: " + claim_text

    matches.sort(key=lambda r: (-r["score"], r["lost_id"], r["found_id"]))
    no_match = [{
        "lost_id": r["id"], "date": r["date"], "report": r["report"],
        "reason": "Manual review required" if r["details"].get("item") == "other"
                  else "No suggested match met the matching rules"
    } for r in lost_reports if r["id"] not in matched_lost]
    unclaimed = [{
        "found_id": r["id"], "date": r["date"], "report": r["report"]
    } for r in found_reports if r["id"] not in matched_found]

    summary = {
        "lost_count": len(lost_reports), "found_count": len(found_reports),
        "match_count": len(matches), "no_match_count": len(no_match),
        "unclaimed_count": len(unclaimed), "manual_review": manual_review,
        "double_claims": {k: v for k, v in claims.items() if len(v) > 1}
    }
    return matches, no_match, unclaimed, summary
