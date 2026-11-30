"""Advisory capability matching; no network, writes, or authorization."""
import json
import sys
from pathlib import Path

def match(docket, capabilities, include_student=False):
    have = set(capabilities)
    result = []
    for a in docket["assignments"]:
        if a["specialist_commission_required"]:
            continue
        if a["programme"] == "student" and not include_student:
            continue
        missing = sorted(set(a["required_capabilities"]) - have)
        result.append({"id": a["id"], "title": a["title"],
                       "priority": a["priority"], "missing": missing,
                       "eligible_for_suggested_scope": not missing,
                       "claim_status": a["claim_status"]})
    return sorted(result, key=lambda x: (bool(x["missing"]), x["priority"] or "P9", x["id"]))

if __name__ == "__main__":
    docket = json.loads(Path(__file__).with_name("docket.json").read_text())
    profile = json.load(sys.stdin)
    print(json.dumps(match(docket, profile["capabilities"], profile.get("include_student", False)), indent=2))
