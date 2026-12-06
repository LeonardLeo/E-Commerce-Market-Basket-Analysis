"""Read grocery item records and construct member-day baskets."""
import csv
import hashlib
from datetime import datetime
from pathlib import Path

SOURCE = Path(__file__).with_name("Market Basket Analysis - Groceries_dataset.csv")
SOURCE_BLOB = "9f32208f50069a272d42131d0969cff2b9d0f850"


def git_blob_sha(path):
    raw = Path(path).read_bytes()
    return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()


def read_baskets(path, require_original=False):
    if require_original and git_blob_sha(path) != SOURCE_BLOB:
        raise ValueError("Input does not match the original Git blob")
    baskets = {}
    rows = 0
    with open(path, encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {"Member_number", "Date", "itemDescription"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("Missing required columns")
        for number, row in enumerate(reader, 2):
            try:
                member = row["Member_number"].strip()
                day = datetime.strptime(row["Date"], "%d-%m-%Y").date()
                item = row["itemDescription"].strip()
                if not member or not item or day.year not in (2014, 2015):
                    raise ValueError("Invalid member, product or year")
            except (ValueError, AttributeError) as error:
                raise ValueError(f"Invalid record on line {number}: {error}") from error
            baskets.setdefault((member, day), set()).add(item)
            rows += 1
    if not baskets:
        raise ValueError("No transactions")
    return baskets, rows
