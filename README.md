<div align="center">

# 🏔️ Aosta Valley Place Names

**Where do the names of the Aosta Valley come from?**<br>
2,365 places in Italy's smallest region, with 2,909 explanations of their names.

[![Data check](https://github.com/Tsadoq/aosta-valley-toponyms/actions/workflows/validate.yml/badge.svg)](https://github.com/Tsadoq/aosta-valley-toponyms/actions/workflows/validate.yml)
[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25691946-257de0)](https://doi.org/10.5281/zenodo.25691946)
[![License: ODbL](https://img.shields.io/badge/license-ODbL_1.0-257de0)](LICENSE)
![Places](https://img.shields.io/badge/places-2%2C365-257de0)
![Explanations](https://img.shields.io/badge/explanations-2%2C909-257de0)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/map-dark.svg">
  <img src="assets/map-light.svg" alt="Map of the Aosta Valley with one dot for each place in the dataset" width="820">
</picture>

</div>

## 👋 What is this?

Every mountain, village, stream and pasture has a name, and most names once meant something.
This dataset collects those meanings for the Aosta Valley, in the Italian Alps.

For each place you get:

- 📍 **where it is**, as a point on the map and a box around it
- 💬 **what the name means**, in Italian, French and English
- 🌱 **the original word** and its language
- 📚 **who says so**, with a link to the source where there is one

When experts disagree, you get every explanation, not just one.

| Name | What it is | Where the name comes from |
|---|---|---|
| **Aosta** | the main town | *Augusta Praetoria*, the Roman colony named after Emperor Augustus |
| **Becca di Nona** | a peak | *nona*, an hour of the day: people told the time by the sun passing over it |
| **Barma de l'Òrs** | a rock shelter | "the bear's shelter", in the local language |
| **Iœt dou Berdzi** | a rock | "the shepherd's bed" |
| **Labourney** | a pasture | "the place of the laburnum trees" |

## 📦 The files

| File | Best for |
|---|---|
| [`data/toponyms.json`](data/toponyms.json) | Everything. This is the main file. |
| [`data/toponyms.csv`](data/toponyms.csv) | Excel, Google Sheets, a quick look |
| [`data/toponyms.geojson`](data/toponyms.geojson) | Maps (QGIS, Leaflet, or GitHub's own viewer) |
| [`schema/toponyms.schema.json`](schema/toponyms.schema.json) | The exact rules the main file follows |

```python
import json

with open("data/toponyms.json", encoding="utf-8") as f:
    places = json.load(f)["places"]

for p in places:
    if p["subtype"] == "peak" and "animal" in p["origin_categories"]:
        print(p["toponym"], "-", p["claims"][0]["explanation"]["en"])
```

## 🗺️ Kinds of place

`type` is the broad kind and `subtype` the exact one.

| Type | Places | Subtypes include |
|---|---:|---|
| ⛰️ `mountain` | 535 | peak, pass, ridge, mountain range, massif |
| 🐄 `farmland_and_woods` | 519 | alpine pasture, field, meadow, pasture, forest, vineyard, orchard |
| 🏘️ `settlement` | 503 | village, hamlet, municipality, town, quarter, parish, ski resort |
| 📌 `locality_or_area` | 233 | locality (the source only says "place"), region |
| 💧 `water` | 179 | stream, lake, glacier, irrigation canal, spring, waterfall, wetland |
| 🪨 `terrain` | 140 | valley, plateau, rock, slope, hill, gully, rock shelter |
| 🏰 `building` | 109 | building, chapel, castle, tower, gate, church, mountain hut |
| 🥾 `route` | 85 | street, square, path, road, bridge, mule track, resting place |
| 🏷️ `name_type` | 62 | a kind of name shared by several places, not one place |

## 🌱 What the names are about

`origin_categories` says what a name refers to. A place can have more than one, so these add up to more than the number of places.

| Category | Places | The name comes from… | Example |
|---|---:|---|---|
| `landform` | 438 | the shape of the land | A Quiéva, "slope" |
| `agriculture_or_pasture` | 325 | farming and grazing | L'Arpìt, "alpine pasture" |
| `person` | 276 | a person or family | Punta Gnifetti, after the climber Giovanni Gnifetti |
| `plant` | 225 | plants and woods | Arolla, "Swiss stone pine" |
| `building_or_settlement` | 190 | buildings and villages | Etavel, "cattle shed" |
| `water` | 164 | streams, lakes, ice | Goilles, "pool" |
| `rock_or_soil` | 156 | rock, stones, soil | Peuterey, "mud" |
| `saint_or_religious` | 107 | saints and worship | Pré-Saint-Didier, "Saint Didier's meadow" |
| `older_place_name` | 93 | another place's name | Col de Peuterey, after Peuterey |
| `colour_or_appearance` | 82 | colour or look | Tête-Blanche, "white head" |
| `unknown` | 82 | no known origin |  |
| `event_or_legend` | 65 | an event or a story | Col du Bataillon d'Aoste, after a First World War battalion |
| `craft_or_activity` | 60 | trades and work | A Tcharbounéra, "charcoal kiln" |
| `animal` | 59 | animals | Louvarin, "wolf" |
| `other` | 55 | something else | Aiguille du Déjeuner, "breakfast" |
| `climate_or_exposure` | 48 | sun, shade, cold | L'Endrèt, "sunny slope" |
| `route_or_boundary` | 45 | roads and borders | Diemoz, "at the twelfth milestone" |
| `time_or_age` | 21 | time of day, old or new | Bec de None, "midday" |
| `people_or_tribe` | 19 | a people | Lé Sarazén, "the Saracens" |
| `relative_position` | 17 | upper, lower, middle, behind | Tchamp Dèrré, "field behind" |
| `ownership_or_law` | 11 | property and rules | Bosco di Ban, a wood protected by law |

<details>
<summary><b>🗣️ Languages</b> (43, in broader groups)</summary>
<br>

| Group | Languages |
|---|---|
| Latin and early Romance | Latin, Vulgar Latin, Late Latin, Medieval Latin, Gallo-Roman, Romance |
| Franco-Provençal | Franco-Provençal, Savoyard, Valais patois |
| French | French, Regional French, Old French, Middle French, Franc-Comtois |
| Occitan | Occitan, Old Occitan, Provençal, Alpine Provençal |
| Italian and Piedmontese | Italian, Piedmontese |
| Spanish | Spanish |
| Germanic | Germanic, Frankish, Burgundian, Lombardic, Old High German, German, Alemannic German, Walser German |
| Celtic | Celtic, Proto-Celtic, Gaulish, Gaelic |
| Pre-Roman, other or undetermined | pre-Latin, pre-Celtic, pre-Indo-European, Ligurian, Illyrian |
| Indo-European | Indo-European |
| Greek | Greek |
| Semitic | Hebrew, Aramaic, Arabic |

An empty list means the source does not name a language.

</details>

<details>
<summary><b>📍 How sure is the position?</b></summary>
<br>

See `location.status`:

| Status | Places | Meaning |
|---|---:|---|
| `located` | 1,830 | Found on a map |
| `approximate` | 190 | Worked out from a description: somewhere within `radius_m` metres of the point |
| `several_places` | 53 | One entry for several places, each listed in `location.places` |
| `several_candidates` | 8 | One place, but not settled which: all candidates are in `location.places` |
| `not_found` | 233 | No reliable position |
| `not_a_place` | 45 | A word or kind of name, not one place |
| `too_large` | 6 | Too big for a point, such as a whole mountain range |

A box can be the real outline or just a square around the point. `location.box_basis` tells you which: with `nominal`, the size of the box means nothing.

</details>

<details>
<summary><b>💬 How sure is the explanation?</b></summary>
<br>

Each explanation is one entry in `claims`, with its own source.

**`certainty`**: how firmly the source puts it: `certain`, `probable`, `uncertain` or `weak`. Empty if not stated.

**`verification.verdict`**: what we found when we looked at the source:

| Verdict | Explanations | Meaning |
|---|---:|---|
| `supported` | 1,995 | The source says this |
| `partly_supported` | 406 | The source covers the name, but something differs or is missing (see `note`) |
| `book_owned` | 302 | From Abbé Henry's book; not compared again with the printed copy |
| `source_unreachable` | 204 | The source could not be opened, so this is unchecked |
| `not_supported` | 2 | The source does not say this |

**`agreement`**: when a place has several explanations, whether they are the `same`, `compatible` or `conflicting`. Otherwise `single_claim`.

</details>

<details>
<summary><b>🔎 All fields of a place</b></summary>
<br>

| Field | Meaning |
|---|---|
| `id` | Fixed identifier, such as `vda-00133` |
| `toponym`, `other_names` | Main name and other spellings |
| `type`, `subtype` | Kind of place |
| `communes`, `area` | Municipalities, and the valley or massif |
| `coordinates` | Latitude and longitude (WGS84), or empty |
| `box` | West, south, east and north limits, or empty |
| `location` | How the position was found, how precise it is, and notes |
| `origin_languages`, `origin_categories` | Summary of all explanations |
| `claims` | The explanations: text in Italian, French and English (`it`, `fr`, `en`), root word, certainty, source, check |
| `explanation_groups` | Which explanations say the same thing |
| `possible_matches` | Other entries that may be the same place |

</details>

## ⚠️ Good to know

- **Not every place could be found.** Where no reliable position exists, the field is empty rather than guessed.
- **It is not a complete list** of the valley's place names.

Found a mistake? Please [open an issue](https://github.com/Tsadoq/aosta-valley-toponyms/issues) with the place's `id`.

## ✅ Checking the data

Every change is tested automatically. To run the same checks yourself:

```sh
pip install -r requirements-dev.txt
python scripts/validate.py   # checks the main file
pytest                       # checks everything, including the validator itself
```

After editing `toponyms.json`, run `python scripts/export.py` to refresh the CSV and GeoJSON files.

## 📖 Citing and reusing

> Villosio, M. (2026). *Aosta Valley Place Names and Their Origins* [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25691946

This DOI always leads to the newest version. To cite one exact version, use the DOI shown for it on Zenodo (1.0.0 is [10.5281/zenodo.25691947](https://doi.org/10.5281/zenodo.25691947)). GitHub's **Cite this repository** button works too.

The dataset is under the [Open Database License (ODbL) 1.0](LICENSE). You can use, share and change it, also commercially, if you credit it and share changed versions of the data under the same licence. Many positions come from OpenStreetMap and other open maps: see [ATTRIBUTION.md](ATTRIBUTION.md).
