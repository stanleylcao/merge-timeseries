import heapq
import gzip
import os
from datetime import datetime
from typing import Iterator, List, Tuple, Optional


TIMESTAMP_FORMAT = "%d/%m/%Y %H:%M:%S.%f"


def parse_timestamp_from_line(line: str) -> Optional[datetime]:
    """
    Parse leading timestamp from a record line.
    """
    line = line.rstrip("\n")
    if not line:
        return None
    try:
        ts_str = line.split(",", 1)[0].strip()
        return datetime.strptime(ts_str, TIMESTAMP_FORMAT)
    except Exception:
        return None


def _open_file(path: str):
    """
    Open a text file, handling gzip compression.
    """
    if path.endswith(".gz"):
        return gzip.open(path, mode="rt", encoding="utf-8", errors="replace")
    return open(path, mode="r", encoding="utf-8", errors="replace")


def merge_files(paths: List[str]) -> Iterator[str]:
    """
    Merge multiple sorted files into one global timestamp-ordered generator.
    Keeps only one line per file in memory.
    """
    files = [_open_file(p) for p in paths]
    # Use python types to indicate stored types in heap
    heap: List[Tuple[datetime, int, int, str]] = []
    # Variable for breaking ties if two records share the same time stamp
    tie_counter = 0

    # Initialize heap with first valid line from each file
    for file_idx, f in enumerate(files):
        for line in f:
            ts = parse_timestamp_from_line(line)
            if ts:  # if we parsed the timestamp successfully
                heapq.heappush(heap, (ts, tie_counter, file_idx, line))
                tie_counter += 1
                break  # only read one line
    try:
        while heap:
            ts, tie_counter, file_idx, line = heapq.heappop(heap)
            yield line.rstrip("\n")
            f = files[file_idx]
            for next_line in f:  # iterate until next valid unseen line
                next_ts = parse_timestamp_from_line(next_line)
                if next_ts:
                    heapq.heappush(
                        heap, (next_ts, tie_counter, file_idx, next_line))
                    tie_counter += 1
                    break
    finally:
        for f in files:
            f.close()


def stream_to_stdout(paths: List[str]):
    """
    Stream merged output to stdout.
    """
    for line in merge_files(paths):
        print(line)


if __name__ == "__main__":
    directory = './sample_inputs'
    files = [os.path.join(directory, f) for f in os.listdir(directory)]
    stream_to_stdout(files)
