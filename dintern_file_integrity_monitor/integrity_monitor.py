from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, csv
from io import StringIO

def sha256_file(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def scan_directory(directory):
    root = Path(directory).expanduser().resolve()
    if not root.is_dir():
        raise ValueError("Select an existing directory.")
    result = {}
    for p in sorted(root.rglob("*")):
        if p.is_file() and not p.is_symlink():
            rel = p.relative_to(root).as_posix()
            result[rel] = {"sha256": sha256_file(p), "size_bytes": p.stat().st_size}
    return result

def save_baseline(directory, baseline_path):
    root = Path(directory).expanduser().resolve()
    data = {"version": 1, "created_at": datetime.now(timezone.utc).isoformat(),
            "directory": str(root), "files": scan_directory(root)}
    target = Path(baseline_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return data

def load_baseline(path):
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError("Baseline not found. Create one first.")
    data = json.loads(p.read_text(encoding="utf-8"))
    if data.get("version") != 1 or not isinstance(data.get("files"), dict):
        raise ValueError("Invalid baseline format.")
    return data

def compare_with_baseline(directory, baseline):
    current, old = scan_directory(directory), baseline["files"]
    timestamp = datetime.now(timezone.utc).isoformat()
    changes = []
    for name in sorted(current.keys() - old.keys()):
        changes.append({"status":"ADDED","file":name,"timestamp":timestamp,
                        "old_sha256":"","new_sha256":current[name]["sha256"]})
    for name in sorted(old.keys() - current.keys()):
        changes.append({"status":"DELETED","file":name,"timestamp":timestamp,
                        "old_sha256":old[name]["sha256"],"new_sha256":""})
    for name in sorted(current.keys() & old.keys()):
        if current[name]["sha256"] != old[name]["sha256"]:
            changes.append({"status":"MODIFIED","file":name,"timestamp":timestamp,
                            "old_sha256":old[name]["sha256"],"new_sha256":current[name]["sha256"]})
    return changes

def export_csv(changes):
    out = StringIO()
    fields = ["status","file","timestamp","old_sha256","new_sha256"]
    writer = csv.DictWriter(out, fieldnames=fields)
    writer.writeheader()
    writer.writerows(changes)
    return out.getvalue()

def export_text(changes, directory):
    lines = ["FILE INTEGRITY MONITOR - CHANGE REPORT",
             f"Directory: {Path(directory).resolve()}",
             f"Generated: {datetime.now(timezone.utc).isoformat()}",
             f"Total changes: {len(changes)}", ""]
    lines += [f"[{x['status']}] {x['file']} | {x['timestamp']}" for x in changes]
    if not changes:
        lines.append("No changes detected.")
    return "\n".join(lines) + "\n"
