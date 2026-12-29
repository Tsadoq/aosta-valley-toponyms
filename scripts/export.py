#!/usr/bin/env python3
"""Rebuild data/toponyms.csv and data/toponyms.geojson from data/toponyms.json."""
import csv
import io
import json

from validate import DATA, load

COLUMNS = ["id", "toponym", "type", "subtype", "communes", "lat", "lon", "location_status", "radius_m",
           "origin_categories", "origin_languages", "agreement", "explanation_it", "explanation_fr", "explanation_en"]


def row(p):
    at, loc = p["coordinates"] or {}, p["location"]
    texts = {k: " | ".join(dict.fromkeys(c["explanation"][k] for c in p["claims"])) for k in ("it", "fr", "en")}
    return [p["id"], p["toponym"], p["type"], p["subtype"], "; ".join(p["communes"]), at.get("lat"), at.get("lon"),
            loc["status"], loc.get("radius_m"), "; ".join(p["origin_categories"]), "; ".join(p["origin_languages"]),
            p["agreement"], texts["it"], texts["fr"], texts["en"]]


def to_csv(data):
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(COLUMNS)
    w.writerows(row(p) for p in data["places"])
    return out.getvalue()


def to_geojson(data):
    def feature(p, at, **extra):
        r = dict(zip(COLUMNS, row(p)))
        keep = ("id", "toponym", "type", "subtype", "location_status", "radius_m",
                "explanation_it", "explanation_fr", "explanation_en")
        props = {k: r[k] for k in keep if r[k] is not None}
        return {"type": "Feature", "geometry": {"type": "Point", "coordinates": [at["lon"], at["lat"]]},
                "properties": {**props, **extra}}

    features = []
    for p in data["places"]:
        if p["coordinates"]:
            features.append(feature(p, p["coordinates"]))
        features += [feature(p, s["coordinates"], part=s["name"]) for s in p["location"].get("places", [])]
    lines = ",\n".join(json.dumps(f, ensure_ascii=False) for f in features)
    return '{"type": "FeatureCollection", "features": [\n' + lines + "\n]}\n"


if __name__ == "__main__":
    data = load(DATA)
    DATA.with_suffix(".csv").write_text(to_csv(data), encoding="utf-8")
    DATA.with_suffix(".geojson").write_text(to_geojson(data), encoding="utf-8")
    print("Wrote toponyms.csv and toponyms.geojson")
