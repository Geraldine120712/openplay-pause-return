"""Download the public Open Play data (pinned commit) and verify SHA-256 hashes.

The data are released under CC0 with a no-re-identification clause. They are not
included in this repository and are fetched from upstream instead.
"""
from pathlib import Path
import hashlib, json, sys, urllib.request

ROOT = Path(__file__).resolve().parents[1]
COMMIT = "7e55b04db889bfc2b2b1df5632271bd048dbe602"
BASE = f"https://raw.githubusercontent.com/digital-wellbeing/open-play/{COMMIT}/"

def targets():
    # Steam (v04): URLs and SHA-256 hashes are recorded in source_manifest.json
    man = json.loads((ROOT / "steam_v04" / "source_manifest.json").read_text())
    for e in man["files"]:
        yield e["url"], ROOT / "steam_v04" / "data" / Path(e["path"]).name, e["sha256"]
    # Switch (v05): input SHA-256 hashes are in source_manifest.json; files come from the pinned upstream commit
    man = json.loads((ROOT / "switch_v05" / "source_manifest.json").read_text())
    upstream = {"nintendo.csv.gz": "data/clean/nintendo.csv.gz",
                "telemetry_nintendo_raw.csv.gz": "data/raw/telemetry_nintendo_raw.csv.gz",
                "survey_intake.csv.gz": "data/clean/survey_intake.csv.gz"}
    for e in man["inputs"]:
        if e["name"] in upstream:  # steam_v04_features.csv.gz is produced by the v04 run
            yield BASE + upstream[e["name"]], ROOT / "switch_v05" / "data" / e["name"], e["sha256"]

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    ok = True
    for url, dest, digest in targets():
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists() and sha256(dest) == digest:
            print("present, hash OK", dest.relative_to(ROOT)); continue
        print("downloading", dest.relative_to(ROOT))
        urllib.request.urlretrieve(url, dest)
        if sha256(dest) != digest:
            print("  SHA-256 mismatch:", dest.relative_to(ROOT)); ok = False
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
