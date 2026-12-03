# Moulin Frat — infrastructure électrique & électronique

Configuration globale des équipements électriques et électroniques du Moulin Frat
(1 Moulin Frat, 89170 Saint-Martin-des-Champs).

**Principe :** les fichiers YAML de `inventaire/` sont la seule source de vérité.
Tout ce qui est dans `docs/` est **généré** — ne pas l'éditer à la main.

## Organisation

```
inventaire/
  zones.yaml            # lieux, calqués sur l'arbre « Le Moulin Frat » de Carnet (avec URL Carnet)
  parcelles.yaml        # 29 parcelles du projet Cadastre Web « Moulin Frat » (lieu-dit, contenance, URL Carnet)
  batiments-cadastre.yaml # emprises de bâtiments IGN, à rattacher à une zone
  plans.yaml            # plans intérieurs : bâtiments, niveaux, pièces ↔ lieux Carnet
  reseau.yaml           # réseaux, VLAN, plages IP, SSID (jamais de mot de passe)
  tableaux/*.yaml       # un fichier par tableau électrique : protections et circuits
  equipements/*.yaml    # un fichier par équipement (ou famille d'équipements)
schema/                 # schémas JSON de validation
tools/build.py          # valide l'inventaire et génère docs/
tools/fetch_geo.py      # télécharge les géométries IGN dans geo/ (GitHub les affiche sur une carte)
plans/                  # images des plans intérieurs (moulin/, ferme/)
docs/                   # plans.md, domaine.md, inventaire.md, electrique.md, reseau.md (générés)
```

## Les trois référentiels

| Outil | Rôle |
|---|---|
| Cadastre Web | Le foncier : parcelles du projet « Moulin Frat » |
| Carnet | Les lieux (arbre d'objets) et les tâches |
| Ce dépôt | Ce qui est installé, où, alimenté par quoi, relié à quoi |

Les identifiants communs sont l'`idu` cadastral (`89352000MD0291`) et l'URL de l'objet Carnet.

## Workflow

```bash
pip install pyyaml jsonschema
python tools/fetch_geo.py       # (ré)génère geo/*.geojson depuis l'IGN
python tools/build.py          # valide + régénère docs/
python tools/build.py --check  # valide seulement (utilisé par la CI)
```

Chaque modification physique (nouveau disjoncteur, équipement remplacé, IP changée)
= un commit. L'historique git devient le journal de l'installation.

## Conventions

- **Identifiants** : `kebab-case`, stables, uniques (`irricall-gsm`, `td-ferme`, `td-ferme-c03`).
- **Liens** : un équipement référence sa `zone`, son `circuit` d'alimentation et, si besoin,
  les équipements auxquels il est relié (`liaisons`).
- **Carnet** : le champ `carnet` contient l'URL de l'objet correspondant dans Carnet
  (les tâches de maintenance restent dans Carnet, pas ici).
- **`a_confirmer: true`** : information à vérifier sur place.
- **Secrets** : aucun mot de passe, code PIN, code d'alarme ou numéro de SIM complet dans ce dépôt.
  Ils restent dans le gestionnaire de mots de passe ; ici on note seulement *où* les trouver.
