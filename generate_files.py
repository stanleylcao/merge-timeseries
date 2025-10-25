"""
Simple example data generator for merge_stream.py.

Creates a few time-sorted files (some gzipped) in ./sample_inputs/
Each record starts with a timestamp: DD/MM/YYYY HH:MM:SS.sss, followed by a sample payload.
"""

import os
from datetime import datetime, timedelta
import random

OUTPUT_DIR = "sample_inputs"
N_FILES = 4
RECORDS_PER_FILE = 10


def generate_records(start_time, n):
    """
    Yield n timestamped lines spaced a few seconds apart.
    """
    records = []
    cur_time = start_time
    for i in range(n):
        delta = timedelta(
            seconds=random.randint(1, 30),
            milliseconds=random.randint(1, 100)
        )
        cur_time += delta
        timestamp_str = cur_time.strftime(
            "%d/%m/%Y %H:%M:%S.%f")[:-3]  # format + milliseconds
        records.append(f"{timestamp_str},value_{i}\n")
    return records


def write_file(path, records):
    # Write in text mode
    with open(path, "w") as f:
        for line in records:
            f.write(line)


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    base_time = datetime(2024, 1, 1, 12, 0, 0)

    for i in range(N_FILES):
        start = base_time + timedelta(seconds=random.randint(0, 10))
        records = generate_records(start, RECORDS_PER_FILE)
        path = os.path.join(OUTPUT_DIR, f"sample_{i + 1}.csv")
        write_file(path, records)
        print(f"Created {path}")

    print(f"\nAll files created in: {os.path.abspath(OUTPUT_DIR)}")


if __name__ == "__main__":
    random.seed(42)  # deterministic behavior
    main()
