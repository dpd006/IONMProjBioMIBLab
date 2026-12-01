from pathlib import Path
import csv
from collections import Counter

# Locate the dataset relative to this script.
DATA_ROOT = Path(__file__).resolve().parent / "SpineCordSharedData"

if not DATA_ROOT.is_dir():
    raise FileNotFoundError(f"Dataset folder not found: {DATA_ROOT}")

event_files = sorted(DATA_ROOT.rglob("*_events.tsv"))
print(f"Found {len(event_files)} event files")

for path in event_files:
    with path.open(newline="") as file:
        reader = csv.DictReader(file, delimiter="\t")
        columns = reader.fieldnames
        rows = list(reader)

    print(f"\n{path.name}")
    print("Number of events:", len(rows))
    print("Columns:", columns)

    for column in ["stimulusConditionCode", "stimulusType", "trial_type"]:
        if columns and column in columns:
            counts = Counter(row[column] for row in rows)
            print(f"{column}: {dict(counts)}")

signal_extensions = {".dat", ".edf", ".bdf", ".vhdr", ".eeg", ".set", ".nwb"}
matched = 0

for events_path in event_files:
    prefix = events_path.name.removesuffix("_events.tsv")

    recordings = [
        path
        for path in events_path.parent.glob(f"{prefix}_ieeg.*")
        if path.suffix.lower() in signal_extensions
    ]

    print(f"\nEvents: {events_path.name}")

    if recordings:
        matched += 1
        for path in recordings:
            print(f"  Signal candidate: {path.name}")
    else:
        print("  No matching signal file found")

print(f"\nEvent tables with signal candidates: {matched}/{len(event_files)}")

# List files larger than 10 MB, regardless of name or format.
large_files = []

for path in DATA_ROOT.rglob("*"):
    if path.is_file():
        size = path.stat().st_size
        if size > 10_000_000:
            large_files.append((path, size))

print(f"\nFiles larger than 10 MB: {len(large_files)}")
for path, size in sorted(large_files):
    print(f"{size / 1_000_000:.1f} MB | {path.relative_to(DATA_ROOT)}")