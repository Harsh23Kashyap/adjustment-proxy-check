"""Check an exported pair note against the shipped data file. Usage: python3 website/tools/check_export.py <note.json>. Exit 0 if it matches."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_data():
    for rel in ("../dist/data.json", "../public/data.json"):
        path = os.path.join(HERE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    raise SystemExit("no data.json next to the checker")


def main(path):
    note = json.load(open(path))
    data = load_data()
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    problems = []
    if digest != data["data_sha256"]:
        problems.append("data.json does not match its own sha256")
    for key in ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "kind", "selected"):
        if key not in note:
            problems.append(f"note lacks {key}")
    if problems:
        return problems
    if note["data_sha256"] != data["data_sha256"]:
        problems.append("note was exported from different data")
    if note["package_version"] != data["package_version"] or note["schema"] != 1 or note["kind"] != "pair-note":
        problems.append("schema, version or kind differs")
    ids = {c["id"] for c in data["claims"]}
    if not note["claim_ids"] or not set(note["claim_ids"]) <= ids:
        problems.append("claim ids missing or unknown")
    for part in ("selected", "compared_with"):
        item = note.get(part)
        if item is None and part == "compared_with":
            continue
        prior = data["priors"].get(item.get("prior"))
        if prior is None:
            problems.append(f"{part}: unknown prior")
            continue
        pair = item.get("pair", {})
        n = pair.get("pair")
        if n not in (1, 2, 3, 4) or prior["pairs"][n - 1] != pair:
            problems.append(f"{part}: pair values differ from data.json")
    if note.get("compared_with") and note["compared_with"].get("prior") == note["selected"].get("prior"):
        problems.append("comparison uses the same prior")
    return problems


if __name__ == "__main__":
    found = main(sys.argv[1])
    for p in found:
        print("FAIL", p)
    print("export check", "FAIL" if found else "PASS")
    sys.exit(1 if found else 0)
