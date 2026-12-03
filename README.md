# Moulin Frat — infrastructure électrique & électronique

Configuration globale des équipements électriques et électroniques du Moulin Frat
(1 Moulin Frat, 89170 Saint-Martin-des-Champs).

**Principe :** les fichiers YAML de `inventaire/` sont la seule source de vérité.
Tout ce qui est dans `docs/` est **généré** — ne pas l'éditer à la main.

## Organisation

```
inventaire/
  zones.yaml            # bâtiments / pièces / extérieurs (la ferme, annexe, poolHouse, pompage…)
  reseau.yaml           # réseaux, VLAN, plages IP, SSID (jamais de mot de passe)
  tableaux/*.yaml       # un fichier par tableau électrique : protections et circuits
  equipements/*.yaml    # un fichier par équipement (ou famille d'équipements)
schema/                 # schémas JSON de validation
tools/build.py          # valide l'inventaire et génère docs/
docs/                   # inventaire.md, electrique.md, reseau.md (générés)
```

## Workflow

```bash
pip install pyyaml jsonschema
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
