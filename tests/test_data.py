"""The published files must always be valid, and the validator must notice broken data."""
import copy
import csv
import io
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import export  # noqa: E402
import validate as v  # noqa: E402

DATA = v.load(v.DATA)

FIRST_RELEASE_COLUMNS = [
    "id", "toponym", "type", "subtype", "communes", "lat", "lon", "location_status", "radius_m",
    "origin_categories", "origin_languages", "agreement", "explanation_it", "explanation_fr"]


def test_fits_schema():
    assert v.schema_errors(DATA) == []


def test_follows_rules():
    assert v.rule_errors(DATA) == []


def test_lists_match_schema():
    assert v.vocabulary_errors(DATA) == []


def test_exports_are_up_to_date():
    assert v.DATA.with_suffix(".csv").read_text(encoding="utf-8") == export.to_csv(DATA)
    assert v.DATA.with_suffix(".geojson").read_text(encoding="utf-8") == export.to_geojson(DATA)


def test_old_csv_columns_keep_their_place():
    header = next(csv.reader(io.StringIO(export.to_csv(DATA))))
    assert header == [*FIRST_RELEASE_COLUMNS, "explanation_en"]


def test_every_language_is_exported():
    p = copy.deepcopy(next(p for p in DATA["places"] if p["coordinates"] and len(p["claims"]) == 2))
    for c, n in zip(p["claims"], ("one", "two")):
        c["explanation"] = {k: f"{n} {k}" for k in ("it", "fr", "en")}
    expected = {f"explanation_{k}": f"one {k} | two {k}" for k in ("it", "fr", "en")}
    row = next(csv.DictReader(io.StringIO(export.to_csv({"places": [p]}))))
    properties = json.loads(export.to_geojson({"places": [p]}))["features"][0]["properties"]
    assert {k: row.get(k) for k in expected} == expected
    assert {k: properties.get(k) for k in expected} == expected


@pytest.mark.skipif(DATA["metadata"]["version"] != "1.1.0", reason="only 1.1.0 is compared with 1.0.0")
def test_only_english_was_added():
    """Release 1.1.0 is 1.0.0 with English, and with a new position for vda-02155."""
    try:
        raw = subprocess.run(["git", "show", "v1.0.0:data/toponyms.json"], cwd=ROOT, capture_output=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("needs a git clone with the tag v1.0.0")
    old, new = json.loads(raw)["places"], copy.deepcopy(DATA["places"])
    for p in new:
        for c in p["claims"]:
            del c["explanation"]["en"], c["details"]["en"]
    for p in old + new:
        if p["id"] == "vda-02155":
            del p["coordinates"], p["box"], p["location"]
    assert [p["id"] for p in new] == [p["id"] for p in old]
    changed = [n["id"] for o, n in zip(old, new) if n != o]
    assert changed == [], "corrected data needs a new version number"


def test_no_position_comes_from_google_maps():
    assert [p["id"] for p in DATA["places"] if "google" in json.dumps(p["location"]).lower()] == []


@pytest.mark.parametrize("field", ["explanation", "details"])
def test_text_without_english_is_refused(field):
    data = copy.deepcopy(DATA)
    i = max(i for i, p in enumerate(data["places"]) if len(p["claims"]) > 1)
    data["places"][i]["claims"][1][field].pop("en", None)
    errors = v.validate(data)
    assert len(errors) == 1, errors[:3]
    assert errors[0].startswith(f"$.places[{i}].claims[1].{field}: ") and "'en'" in errors[0]


def test_version_is_the_same_everywhere():
    version = DATA["metadata"]["version"]
    assert f"\nversion: {version}\n" in (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    assert json.loads((ROOT / ".zenodo.json").read_text(encoding="utf-8"))["version"] == version


def test_readme_numbers_are_current():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for n in (DATA["metadata"]["places"], DATA["metadata"]["claims"]):
        assert f"{n:,}" in readme
    places, claims = DATA["places"], [c for p in DATA["places"] for c in p["claims"]]
    expected = sorted([
        *Counter(p["type"] for p in places).items(),
        *Counter(c for p in places for c in p["origin_categories"]).items(),
        *Counter(p["location"]["status"] for p in places).items(),
        *Counter(c["verification"]["verdict"] for c in claims).items(),
    ])
    rows = re.findall(r"^\| [^|`]*`(\w+)` \| ([\d,]+) \|", readme, re.M)
    assert sorted((k, int(n.replace(",", ""))) for k, n in rows) == expected


# Each case breaks a small copy in one way; the validator has to report it.
def drop_name(d): del d["places"][0]["toponym"]
def extra_field(d): d["places"][0]["colour"] = "red"
def unknown_type(d): d["places"][0]["type"] = "planet"
def wrong_subtype(d): d["places"][0].update(type="water", subtype="peak")
def unknown_language(d): d["places"][0]["claims"][0]["origin_languages"] = ["Klingon"]
def text_latitude(d): d["places"][0]["coordinates"]["lat"] = "45.6"
def missing_point(d): d["places"][0]["coordinates"] = None
def no_claims(d): d["places"][0]["claims"] = []
def point_outside_box(d): d["places"][0]["coordinates"]["lat"] += 1
def upside_down_box(d): b = d["places"][0]["box"]; b["north"], b["south"] = b["south"], b["north"]
def repeated_id(d): d["places"][1]["id"] = d["places"][0]["id"]
def wrong_count(d): d["metadata"]["places"] += 1
def list_drift(d): d["metadata"]["vocabularies"]["languages"]["Klingon"] = "Other"


BREAKS = [drop_name, extra_field, unknown_type, wrong_subtype, unknown_language, text_latitude, missing_point,
          no_claims, point_outside_box, upside_down_box, repeated_id, wrong_count, list_drift]


def small_copy():
    places = [p for p in DATA["places"] if p["location"]["status"] == "located" and p["box"]
              and len(p["claims"]) == 1 and not p["possible_matches"]][:3]
    d = copy.deepcopy({"metadata": DATA["metadata"], "places": places})
    d["metadata"].update(places=3, claims=3)
    return d


def test_small_copy_is_valid():
    assert v.validate(small_copy()) == []


@pytest.mark.parametrize("break_it", BREAKS, ids=lambda f: f.__name__)
def test_broken_data_is_noticed(break_it):
    d = small_copy()
    break_it(d)
    assert v.validate(d)


@pytest.mark.parametrize("text", ['{"a": 1, "a": 2}', '{"a": NaN}', '{"a": 1,}', ""])
def test_bad_json_is_refused(text, tmp_path):
    f = tmp_path / "bad.json"
    f.write_text(text)
    with pytest.raises(ValueError):
        v.load(f)
