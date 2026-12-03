#!/usr/bin/env python3
"""Télécharge depuis le Parcellaire Express de l'IGN (Géoplateforme) :
  - geo/parcelles.geojson : les parcelles listées dans inventaire/parcelles.yaml
  - geo/batiments.geojson : les bâtiments listés dans inventaire/batiments-cadastre.yaml
Les propriétés de l'inventaire (lieu-dit, zone, lien Carnet) sont recopiées dans le GeoJSON.

Usage : python tools/fetch_geo.py      (nécessite un accès à data.geopf.fr)
"""
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
WFS = "https://data.geopf.fr/wfs/ows"
LAYER = "CADASTRALPARCELS.PARCELLAIRE_EXPRESS:{}"


def get_features(layer: str, cql: str) -> list[dict]:
    params = {
        "SERVICE": "WFS", "VERSION": "2.0.0", "REQUEST": "GetFeature",
        "TYPENAMES": LAYER.format(layer), "OUTPUTFORMAT": "application/json",
        "COUNT": "1000", "CQL_FILTER": cql,
    }
    url = f"{WFS}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)["features"]


def round_coords(c, nd=6):
    return [round(c[0], nd), round(c[1], nd)] if isinstance(c[0], (int, float)) else [round_coords(x, nd) for x in c]


def write(path: Path, feats: list[dict]):
    for f in feats:
        f["geometry"]["coordinates"] = round_coords(f["geometry"]["coordinates"])
        f.pop("id", None)
        f.pop("geometry_name", None)
    path.write_text(json.dumps({"type": "FeatureCollection", "features": feats},
                               ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{path.relative_to(ROOT)} : {len(feats)} objets")


inv = ROOT / "inventaire"
parcelles = {p["idu"]: p for p in yaml.safe_load((inv / "parcelles.yaml").read_text(encoding="utf-8"))["parcelles"]}
batiments = {b["gid"]: b for b in yaml.safe_load((inv / "batiments-cadastre.yaml").read_text(encoding="utf-8"))["batiments"]}

(ROOT / "geo").mkdir(exist_ok=True)

ids = ",".join(f"'{i}'" for i in parcelles)
feats = get_features("parcelle", f"idu IN ({ids})")
for f in feats:
    p = parcelles[f["properties"]["idu"]]
    f["properties"] = {k: v for k, v in {
        "idu": p["idu"], "parcelle": f"{p['section']} {p['numero']}", "lieu_dit": p.get("lieu_dit"),
        "contenance_m2": f["properties"].get("contenance"), "zone": p.get("zone"), "carnet": p.get("carnet"),
        "fill": "#32a66d", "fill-opacity": 0.35, "stroke": "#075539",
    }.items() if v is not None}
write(ROOT / "geo" / "parcelles.geojson", feats)

gids = ",".join(str(g) for g in batiments)
feats = get_features("batiment", f"gid IN ({gids})")
for f in feats:
    b = batiments[f["properties"]["gid"]]
    f["properties"] = {k: v for k, v in {
        "gid": b["gid"], "type": b["type"], "zone": b.get("zone") or "à attribuer",
        "fill": "#7b3fa0" if b.get("zone") else "#d9534f", "fill-opacity": 0.6, "stroke": "#3d1f50",
    }.items() if v is not None}
write(ROOT / "geo" / "batiments.geojson", feats)
