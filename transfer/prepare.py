"""Rebuild compact ACS and PLACES inputs from the source lock and repository Gazetteer."""

import csv
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent / "examples/real-data-cases/projects/spatial-equity-planning"
STATES = {
    "09": "CT",
    "10": "DE",
    "11": "DC",
    "23": "ME",
    "24": "MD",
    "33": "NH",
    "44": "RI",
    "50": "VT",
    "54": "WV",
}
TABLES = {"b01003": (1,), "b17001": (1, 2), "b19013": (1,), "b08301": (1, 10), "b25064": (1,)}
FIELDS = "geoid latitude longitude population poverty_population poverty_count median_household_income workers public_transit_workers median_gross_rent".split()


def prepare(folder):
    sources = json.loads((HERE / "sources.json").read_text())

    def locked(p):
        if hashlib.sha256(p.read_bytes()).hexdigest() != sources[p.name]["sha256"]:
            raise ValueError(f"Source revision: {p.name}")
        return p

    rows = {}
    with zipfile.ZipFile(locked(PROJECT / "data/raw/2023_Gaz_tracts_national.zip")) as z:
        with z.open(z.namelist()[0]) as g:
            for line in io.TextIOWrapper(g):
                a = line.strip().split("\t")
                if a[0] in STATES.values():
                    rows[a[1]] = [a[1], *a[-2:]]
    for name, fields in TABLES.items():
        with locked(folder / (name + ".dat")).open() as f:
            header = f.readline().strip().split("|")
            cols = [header.index(f"{name.upper()}_E{i:03}") for i in fields]
            for line in f:
                if line.startswith("1400000US") and line[9:20] in rows:
                    a = line.rstrip("\n").split("|")
                    rows[line[9:20]].extend(a[c] if a[c] and float(a[c]) >= 0 else "" for c in cols)
    with (HERE / "data/processed/analysis.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(FIELDS)
        for tract, row in sorted(rows.items()):
            if len(row) != len(FIELDS):
                raise ValueError(tract)
            w.writerow(row)
    places = {}
    for state in STATES.values():
        values = json.loads(locked(folder / (state + ".json")).read_text())
        assert len({r["tractfips"] for r in values}) == len(values) < 10000
        places[state] = [
            [
                r["tractfips"],
                *r["geolocation"]["coordinates"][::-1],
                int(r["totalpop18plus"]),
                float(r["lacktrpt_crudeprev"]) if r.get("lacktrpt_crudeprev") else None,
            ]
            for r in values
        ]
    (HERE / "places.json").write_text(json.dumps(places, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    prepare(Path(sys.argv[1]))
