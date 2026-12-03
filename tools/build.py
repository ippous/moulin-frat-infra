#!/usr/bin/env python3
"""Valide l'inventaire du Moulin Frat et génère la documentation dans docs/.

Usage :
    python tools/build.py           # valide puis régénère docs/
    python tools/build.py --check   # valide seulement (code retour != 0 si erreur)
"""
from __future__ import annotations

import ipaddress
import json
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
INV = ROOT / "inventaire"
SCHEMA = ROOT / "schema"
DOCS = ROOT / "docs"

errors: list[str] = []


def load(path: Path):
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def validate(data, schema_name: str, where: Path):
    schema = json.loads((SCHEMA / schema_name).read_text(encoding="utf-8"))
    for e in Draft202012Validator(schema).iter_errors(data):
        loc = "/".join(str(p) for p in e.absolute_path) or "(racine)"
        errors.append(f"{where.relative_to(ROOT)} : {loc} : {e.message}")


# ---------------------------------------------------------------- chargement
zones_file = INV / "zones.yaml"
zones_doc = load(zones_file)
validate(zones_doc, "zones.schema.json", zones_file)
zones = {z["id"]: z for z in zones_doc.get("zones", [])}

parc_file = INV / "parcelles.yaml"
parc_doc = load(parc_file)
validate(parc_doc, "parcelles.schema.json", parc_file)
parcelles = {p["idu"]: p for p in parc_doc.get("parcelles", [])}

bat_file = INV / "batiments-cadastre.yaml"
bat_doc = load(bat_file)
validate(bat_doc, "batiments.schema.json", bat_file)
batiments = bat_doc.get("batiments", [])

plans_file = INV / "plans.yaml"
plans_doc = load(plans_file)
validate(plans_doc, "plans.schema.json", plans_file)
plans = plans_doc.get("batiments", [])

reseau_file = INV / "reseau.yaml"
reseau_doc = load(reseau_file)
validate(reseau_doc, "reseau.schema.json", reseau_file)
reseaux = {r["id"]: r for r in reseau_doc.get("reseaux", [])}

tableaux, circuits = {}, {}
for f in sorted((INV / "tableaux").glob("*.yaml")):
    t = load(f)
    validate(t, "tableau.schema.json", f)
    tableaux[t["id"]] = t
    for p in t.get("protections", []):
        for c in p.get("circuits", []):
            c["_tableau"], c["_protection"] = t["id"], p["id"]
            circuits[c["id"]] = c

equipements = {}
for f in sorted((INV / "equipements").glob("*.yaml")):
    doc = load(f)
    validate(doc, "equipements.schema.json", f)
    for e in doc.get("equipements", []):
        if e["id"] in equipements:
            errors.append(f"identifiant d'équipement en double : {e['id']}")
        e["_fichier"] = f.name
        equipements[e["id"]] = e

# ------------------------------------------------------- cohérence croisée
all_ids = [*zones, *reseaux, *tableaux, *circuits, *equipements]
dups = {i for i in all_ids if all_ids.count(i) > 1}
for d in sorted(dups):
    errors.append(f"identifiant utilisé plusieurs fois : {d}")

for w in reseau_doc.get("wifi", []):
    if w["reseau"] not in reseaux:
        errors.append(f"Wi-Fi {w['ssid']} : réseau inconnu « {w['reseau']} »")

for z in zones.values():
    if z.get("parcelle") and z["parcelle"] not in parcelles:
        errors.append(f"zone {z['id']} : parcelle inconnue « {z['parcelle']} »")
    if z.get("parent") and z["parent"] not in zones:
        errors.append(f"zone {z['id']} : parent inconnu « {z['parent']} »")

for p in parcelles.values():
    if p.get("zone") and p["zone"] not in zones:
        errors.append(f"parcelle {p['idu']} : zone inconnue « {p['zone']} »")
for b in batiments:
    if b.get("zone") and b["zone"] not in zones:
        errors.append(f"bâtiment IGN {b['gid']} : zone inconnue « {b['zone']} »")
    if b.get("parcelle") and b["parcelle"] not in parcelles:
        errors.append(f"bâtiment IGN {b['gid']} : parcelle hors projet « {b['parcelle']} »")

for pb in plans:
    if pb.get("zone") and pb["zone"] not in zones:
        errors.append(f"plan {pb['id']} : zone inconnue « {pb['zone']} »")
    for nv in pb["niveaux"]:
        if nv.get("image") and not (ROOT / nv["image"]).exists():
            errors.append(f"plan {pb['id']} : image introuvable « {nv['image']} »")
        for pc in nv["pieces"]:
            if pc.get("zone") and pc["zone"] not in zones:
                errors.append(f"plan {pb['id']} / {pc['nom']} : zone inconnue « {pc['zone']} »")

for t in tableaux.values():
    if t["zone"] not in zones:
        errors.append(f"tableau {t['id']} : zone inconnue « {t['zone']} »")
    if t.get("alimente_par") and t["alimente_par"] not in circuits:
        errors.append(f"tableau {t['id']} : circuit amont inconnu « {t['alimente_par']} »")

ips: dict[str, str] = {}
for e in equipements.values():
    if e.get("zone") and e["zone"] not in zones:
        errors.append(f"équipement {e['id']} : zone inconnue « {e['zone']} »")
    if e.get("circuit") and e["circuit"] not in circuits:
        errors.append(f"équipement {e['id']} : circuit inconnu « {e['circuit']} »")
    for dz in e.get("dessert", []):
        if dz not in zones:
            errors.append(f"équipement {e['id']} : zone desservie inconnue « {dz} »")
    for l in e.get("liaisons", []):
        if l not in equipements:
            errors.append(f"équipement {e['id']} : liaison vers équipement inconnu « {l} »")
    net = e.get("reseau")
    if net:
        r = reseaux.get(net["reseau"])
        if not r:
            errors.append(f"équipement {e['id']} : réseau inconnu « {net['reseau']} »")
        elif net.get("ip"):
            if ipaddress.ip_address(net["ip"]) not in ipaddress.ip_network(r["cidr"]):
                errors.append(f"équipement {e['id']} : IP {net['ip']} hors de {r['cidr']}")
            if net["ip"] in ips:
                errors.append(f"IP {net['ip']} attribuée à {ips[net['ip']]} et {e['id']}")
            ips[net["ip"]] = e["id"]

if errors:
    print("Inventaire invalide :", *errors, sep="\n  - ")
    sys.exit(1)
print(f"OK : {len(zones)} zones, {len(parcelles)} parcelles, {len(batiments)} bâtiments IGN, "
      f"{len(tableaux)} tableaux, {len(circuits)} circuits, {len(equipements)} équipements.")
if "--check" in sys.argv:
    sys.exit(0)

# --------------------------------------------------------------- génération
HEADER = "<!-- Fichier généré par tools/build.py — ne pas éditer à la main. -->\n\n"
flag = lambda o: " ⚠️" if o.get("a_confirmer") else ""
mid = lambda s: s.replace("-", "_")


def zone_path(zid: str) -> str:
    parts = []
    while zid:
        parts.append(zones[zid]["nom"])
        zid = zones[zid].get("parent")
    return " › ".join(reversed(parts))


DOCS.mkdir(exist_ok=True)

# inventaire.md
lines = [HEADER, "# Inventaire des équipements\n\n⚠️ = à confirmer sur place.\n"]
for zid in zones:
    items = [e for e in equipements.values() if e.get("zone") == zid]
    if not items:
        continue
    lines.append(f"\n## {zone_path(zid)}\n\n| Équipement | Catégorie | Fabricant / modèle | Alimentation | Réseau |\n|---|---|---|---|---|")
    for e in items:
        fab = " ".join(x for x in (e.get("fabricant"), e.get("modele")) if x) or "—"
        circ = e.get("circuit")
        alim = f"{circ} ({circuits[circ]['libelle']})" if circ else "—"
        ip = e.get("reseau", {}).get("ip", "—")
        nom = f"[{e['nom']}]({e['carnet']})" if e.get("carnet") else e["nom"]
        empl = f"<br/>📍 {e['emplacement']}" if e.get("emplacement") else ""
        if e.get("etat") and e["etat"] != "en-service":
            empl = f" — **{e['etat'].replace('-', ' ')}**" + empl
        lines.append(f"| {nom}{flag(e)} `{e['id']}`{empl} | {e.get('categorie','—')} | {fab} | {alim} | {ip} |")
sans_zone = [e for e in equipements.values() if not e.get("zone")]
if sans_zone:
    lines.append("\n## Sans zone\n")
    lines += [f"- {e['nom']} `{e['id']}`" for e in sans_zone]
(DOCS / "inventaire.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

# domaine.md : arbre des zones (avec liens Carnet), parcelles, bâtiments IGN
def tree(zid: str, depth: int, out: list):
    z = zones[zid]
    nom = f"[{z['nom']}]({z['carnet']})" if z.get("carnet") else z["nom"]
    nb = sum(1 for e in equipements.values() if e.get("zone") == zid)
    extra = ""
    if z.get("etat") == "en-projet":
        extra += " — *en projet*"
    if z.get("parcelle"):
        extra += f" — parcelle {z['parcelle'][-6:-4]} {z['parcelle'][-4:]}"
    if z.get("emplacement"):
        extra += f" ({z['emplacement']})"
    out.append(f"{'  ' * depth}- {nom} `{zid}`{flag(z)}{extra}" + (f" — {nb} équipement(s)" if nb else ""))
    for c in (c for c in zones.values() if c.get("parent") == zid):
        tree(c["id"], depth + 1, out)

d = [HEADER, "# Domaine\n\nCarte des parcelles et bâtiments : [`geo/`](../geo/) "
     "(GitHub affiche les fichiers .geojson sur une carte).\n\n## Lieux\n"]
for root in (z for z in zones.values() if not z.get("parent")):
    tree(root["id"], 0, d)
total = sum(p.get("contenance_m2", 0) for p in parcelles.values())
d.append(f"\n## Parcelles cadastrales — {len(parcelles)} parcelles, {total / 10000:.2f} ha\n")
d.append("| Parcelle | Lieu-dit | Contenance | Zone | Bâtiments IGN |\n|---|---|---|---|---|")
for p in sorted(parcelles.values(), key=lambda p: p["idu"]):
    lien = f"[{p['section']} {p['numero']}]({p['carnet']})" if p.get("carnet") else f"{p['section']} {p['numero']}"
    nb = sum(1 for b in batiments if b.get("parcelle") == p["idu"])
    d.append(f"| {lien} | {p.get('lieu_dit','')} | {p.get('contenance_m2','?')} m² | {p.get('zone','—')} | {nb or ''} |")
d.append("\n## Bâtiments du cadastre (IGN)\n\n| gid | Type | Emprise | Parcelle | Zone |\n|---|---|---|---|---|")
for b in batiments:
    par = (b.get("parcelle") or "hors projet")[-6:]
    zone = zones[b["zone"]]["nom"] if b.get("zone") else "⚠️ à attribuer"
    d.append(f"| {b['gid']} | {b['type']} | {b.get('surface_m2','?')} m² | {par} | {zone} |")
(DOCS / "domaine.md").write_text("\n".join(d) + "\n", encoding="utf-8")

# plans.md : plans par bâtiment et niveau, correspondance pièces ↔ lieux Carnet
pl = [HEADER, "# Plans intérieurs\n\n🔌 = pièce technique. ⚠️ = correspondance à confirmer.\n"]
tech = []
for pb in plans:
    z = zones.get(pb.get("zone"))
    lien = f" — lieu Carnet : [{z['nom']}]({z['carnet']}){flag(pb)}" if z else " — lieu Carnet : *à définir*"
    pl.append(f"\n## {pb['nom']}{lien}\n")
    if pb.get("notes"):
        pl.append(f"{pb['notes']}\n")
    for nv in pb["niveaux"]:
        pl.append(f"\n### {nv['niveau']}\n")
        if nv.get("image"):
            pl.append(f"![{pb['nom']} — {nv['niveau']}](../{nv['image']})\n")
        pl.append("| Pièce (plan) | Lieu Carnet | Notes |\n|---|---|---|")
        for pc in nv["pieces"]:
            zz = zones.get(pc.get("zone"))
            cel = f"[{zz['nom']}]({zz['carnet']}){flag(pc)}" if zz else "—"
            ic = "🔌 " if pc.get("technique") else ""
            pl.append(f"| {ic}{pc['nom']} | {cel} | {pc.get('notes','')} |")
            if pc.get("technique"):
                tech.append(f"- **{pc['nom']}** — {pb['nom']}, {nv['niveau']}" + (f" : {pc['notes']}" if pc.get("notes") else ""))
if tech:
    pl.insert(2, "\n## Pièces techniques\n\n" + "\n".join(tech) + "\n")
(DOCS / "plans.md").write_text("\n".join(pl) + "\n", encoding="utf-8")

# electrique.md (Mermaid : tableau → protection → circuit → équipements)
m = ["```mermaid", "flowchart LR"]
m_liens: set[str] = set()
for t in tableaux.values():
    m.append(f'  {mid(t["id"])}[["{t["nom"]}{flag(t)}"]]')
    if t.get("alimente_par"):
        m.append(f"  {mid(t['alimente_par'])} --> {mid(t['id'])}")
    for p in t.get("protections", []):
        lib = f"{p['type']} {p.get('calibre_a','?')}A"
        if p.get("sensibilite_ma"):
            lib += f" {p['sensibilite_ma']}mA"
        m.append(f'  {mid(p["id"])}{{"{lib}"}}')
        m.append(f"  {mid(t['id'])} --> {mid(p['id'])}")
        for c in p.get("circuits", []):
            m.append(f'  {mid(c["id"])}("{c["id"]}<br/>{c["libelle"]} — {c.get("calibre_a","?")}A{flag(c)}")')
            m.append(f"  {mid(p['id'])} --> {mid(c['id'])}")
for e in equipements.values():
    if e.get("circuit"):
        m.append(f'  {mid(e["id"])}["{e["nom"]}{flag(e)}"]')
        m.append(f"  {mid(e['circuit'])} --> {mid(e['id'])}")
    prev = mid(e["id"])
    for dz in e.get("dessert", []):  # trajet ordonné : pompe → zone 1 → zone 2…
        m.append(f'  z_{mid(dz)}(["{zones[dz]["nom"]}"])')
        lien = f"{prev} == eau ==> z_{mid(dz)}"
        if lien not in m_liens:
            m_liens.add(lien)
            m.append("  " + lien)
        prev = f"z_{mid(dz)}"
    for l in e.get("liaisons", []):
        m.append(f'  {mid(l)}["{equipements[l]["nom"]}{flag(equipements[l])}"]')
        m.append(f"  {mid(e['id'])} -.-> {mid(l)}")
m.append("```")
(DOCS / "electrique.md").write_text(
    HEADER + "# Schéma électrique\n\nTrait plein : alimentation. Pointillé : commande / liaison.\n\n"
    + "\n".join(m) + "\n", encoding="utf-8")

# reseau.md
r = [HEADER, "# Réseau\n"]
for net in reseaux.values():
    r.append(f"\n## {net['nom']}{flag(net)} — `{net['cidr']}`\n")
    if net.get("passerelle"):
        r.append(f"Passerelle : {net['passerelle']}\n")
    r.append("| IP | Équipement | Administration |\n|---|---|---|")
    rows = [(e["reseau"].get("ip", ""), e) for e in equipements.values()
            if e.get("reseau", {}).get("reseau") == net["id"]]
    for ip, e in sorted(rows, key=lambda x: ipaddress.ip_address(x[0]) if x[0] else ipaddress.ip_address("0.0.0.0")):
        admin = e["reseau"].get("admin", "—")
        r.append(f"| {ip or 'DHCP'} | {e['nom']} `{e['id']}` | {admin} |")
wifis = reseau_doc.get("wifi", [])
if wifis:
    r.append("\n## Wi-Fi\n\n| SSID | Réseau | Bandes | Mot de passe |\n|---|---|---|---|")
    for w in wifis:
        r.append(f"| {w['ssid']} | {reseaux.get(w['reseau'], {}).get('nom', w['reseau'])} | {', '.join(w.get('bandes', [])) or '—'} | {w.get('secret', '—')} |")
(DOCS / "reseau.md").write_text("\n".join(r) + "\n", encoding="utf-8")

print("docs/ régénéré.")
