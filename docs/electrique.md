<!-- Fichier généré par tools/build.py — ne pas éditer à la main. -->

# Schéma électrique

Trait plein : alimentation. Pointillé : commande / liaison.

```mermaid
flowchart LR
  td_ferme[["Tableau principal — la ferme ⚠️"]]
  td_ferme_ag{"interrupteur-differentiel 40A 30mA"}
  td_ferme --> td_ferme_ag
  td_ferme_c01("td-ferme-c01<br/>Éclairage RDC — 10A")
  td_ferme_ag --> td_ferme_c01
  td_ferme_c02("td-ferme-c02<br/>Prises séjour — 16A")
  td_ferme_ag --> td_ferme_c02
  td_ferme_c03("td-ferme-c03<br/>Départ annexe / pompage — 20A ⚠️")
  td_ferme_ag --> td_ferme_c03
  irricall_gsm["Module de commande de pompage IRRICALL GSM ⚠️"]
  td_ferme_c03 --> irricall_gsm
  pompe_1["Pompe 1 ⚠️"]
  irricall_gsm -.-> pompe_1
  pompe_2["Pompe 2 ⚠️"]
  irricall_gsm -.-> pompe_2
```
