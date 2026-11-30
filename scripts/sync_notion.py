"""Weekly AtCoder Problems -> Notion sync. Python standard library only."""
import argparse
import collections
import datetime as dt
import json
import math
import os
import re
import time
import urllib.parse
import urllib.request

BASE = "https://kenkoooo.com/atcoder"
NOTION = "https://api.notion.com/v1"
JST = dt.timezone(dt.timedelta(hours=9))
last_request = 0.0


def request(url, *, token=None, method="GET", payload=None):
    global last_request
    headers = {"User-Agent": "atcoder-weekly-sync/1.0", "Accept": "application/json"}
    if token:
        headers.update({"Authorization": "Bearer " + token,
                        "Notion-Version": "2025-09-03"})
    if payload is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, headers=headers, method=method,
                                 data=json.dumps(payload).encode() if payload is not None else None)
    time.sleep(max(0, 1.1 - (time.monotonic() - last_request)))
    last_request = time.monotonic()
    with urllib.request.urlopen(req, timeout=90) as response:
        return json.load(response)


def submissions(user):
    cursor = 0
    seen = {}
    while True:
        query = urllib.parse.urlencode({"user": user, "from_second": cursor})
        batch = request(BASE + "/atcoder-api/v3/user/submissions?" + query)
        if not isinstance(batch, list):
            raise ValueError("Unexpected submissions response")
        for entry in batch:
            seen[entry["id"]] = entry
        if len(batch) < 500:
            return list(seen.values())
        next_cursor = max(e["epoch_second"] for e in batch)
        if next_cursor <= cursor:
            raise RuntimeError("Submission pagination stalled; refusing partial sync")
        cursor = next_cursor


def first_accepts(entries):
    accepted = {}
    for entry in entries:
        if entry["result"] == "AC":
            pid = entry["problem_id"]
            accepted[pid] = min(accepted.get(pid, float("inf")), entry["epoch_second"])
    return accepted


def difficulty(model):
    value = model.get("difficulty")
    if value is None:
        return None
    return math.floor((400 * math.exp(value / 400 - 1) if value < 400 else value) + 0.5)


def band(value):
    if value is None:
        return "不明"
    return ["灰", "茶", "緑", "水", "青", "黄", "橙", "赤"][min(7, max(0, value // 400))]


def notion_rows(token, source):
    cursor = None
    while True:
        body = {"page_size": 100}
        if cursor:
            body["start_cursor"] = cursor
        result = request(f"{NOTION}/data_sources/{source}/query",
                         token=token, method="POST", payload=body)
        yield from result["results"]
        if not result["has_more"]:
            return
        cursor = result["next_cursor"]


def title_text(prop):
    return "".join(part.get("plain_text", "") for part in prop.get("title", []))


def sync(token, source, models, problems, accepts, dry_run):
    schema = request(f"{NOTION}/data_sources/{source}", token=token)["properties"]
    required = {"問題": "title", "問題URL": "url", "Difficulty": "number"}
    for name, kind in required.items():
        if schema.get(name, {}).get("type") != kind:
            raise RuntimeError(f"Missing or incompatible Notion property: {name}")
    if "AC確認" not in schema:
        if not dry_run:
            request(f"{NOTION}/data_sources/{source}", token=token, method="PATCH",
                    payload={"properties": {"AC確認": {"checkbox": {}}}})
    elif schema["AC確認"]["type"] != "checkbox":
        raise RuntimeError("AC確認 must be a checkbox")
    count = 0
    for row in notion_rows(token, source):
        props = row["properties"]
        url = props["問題URL"]["url"] or ""
        match = re.search(r"/tasks/([a-zA-Z0-9_]+)(?:[/?#]|$)", url)
        if not match:
            continue
        pid = match.group(1)
        updates = {}
        diff = difficulty(models.get(pid, {}))
        if diff is not None and props["Difficulty"]["number"] != diff:
            updates["Difficulty"] = {"number": diff}
        if pid in problems:
            problem = problems[pid]
            label = problem.get("title") or problem.get("name")
            if label and title_text(props["問題"]) != label:
                # Keep contest and problem ID visible regardless of title format.
                prefix = pid.replace("_", " ").upper()
                full = label if label.startswith(prefix) else f"{prefix} - {label}"
                if title_text(props["問題"]) != full:
                    updates["問題"] = {"title": [{"text": {"content": full}}]}
        if props.get("AC確認", {}).get("checkbox") != (pid in accepts):
            updates["AC確認"] = {"checkbox": pid in accepts}
        if updates:
            if not dry_run:
                request(f"{NOTION}/pages/{row['id']}", token=token, method="PATCH",
                        payload={"properties": updates})
            count += 1
    return count


def report(accepts, models, now):
    cutoff = int((now - dt.timedelta(days=7)).timestamp())
    recent = sorted(pid for pid, epoch in accepts.items() if epoch >= cutoff)
    counts = collections.Counter(band(difficulty(models.get(pid, {}))) for pid in recent)
    lines = [f"AtCoder weekly summary ({now:%Y-%m-%d %H:%M} JST)",
             f"Total unique AC: {len(accepts)}", f"New AC (last 7 days): {len(recent)}",
             "Difficulty: " + " / ".join(f"{key} {counts[key]}" for key in
                                          ["灰", "茶", "緑", "水", "青", "黄", "橙", "赤", "不明"])]
    lines += [f"- {pid}: {difficulty(models.get(pid, {}))}" for pid in recent]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    user = os.environ.get("ATCODER_USER", "nkoji21")
    token = os.environ.get("NOTION_TOKEN")
    source = os.environ.get("NOTION_DATA_SOURCE_ID")
    if not args.dry_run and not (token and source):
        parser.error("NOTION_TOKEN and NOTION_DATA_SOURCE_ID are required")
    models = request(BASE + "/resources/problem-models.json")
    problems = {p["id"]: p for p in request(BASE + "/resources/problems.json")}
    accepts = first_accepts(submissions(user))
    summary = report(accepts, models, dt.datetime.now(JST))
    print(summary)
    if token and source:
        count = sync(token, source, models, problems, accepts, args.dry_run)
        summary += f"\nNotion rows {'to update' if args.dry_run else 'updated'}: {count}"
        print(summary.splitlines()[-1])
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
            out.write(summary + "\n")


if __name__ == "__main__":
    main()
