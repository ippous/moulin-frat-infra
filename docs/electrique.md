<!-- Fichier généré par tools/build.py — ne pas éditer à la main. -->

# Schéma électrique

Trait plein : alimentation. Pointillé : commande / liaison.

```mermaid
flowchart LR
  td_maison[["Tableau principal — maison ⚠️"]]
  td_maison_ag{"interrupteur-differentiel 40A 30mA"}
  td_maison --> td_maison_ag
  td_maison_c01("td-maison-c01<br/>Éclairage RDC — 10A")
  td_maison_ag --> td_maison_c01
  td_maison_c02("td-maison-c02<br/>Prises séjour — 16A")
  td_maison_ag --> td_maison_c02
  td_maison_c03("td-maison-c03<br/>Départ annexe / pompage — 20A ⚠️")
  td_maison_ag --> td_maison_c03
  td_pompe_clairiere[["Tableau pompe clairière ⚠️"]]
  td_pompe_clairiere_p1{"autre ?A"}
  td_pompe_clairiere --> td_pompe_clairiere_p1
  td_pompe_clairiere_c01("td-pompe-clairiere-c01<br/>Pompe clairière — ?A ⚠️")
  td_pompe_clairiere_p1 --> td_pompe_clairiere_c01
  irricall_gsm["Module de commande de pompage IRRICALL GSM ⚠️"]
  td_maison_c03 --> irricall_gsm
  pompe_1["Pompe 1 ⚠️"]
  irricall_gsm -.-> pompe_1
  pompe_2["Pompe 2 ⚠️"]
  irricall_gsm -.-> pompe_2
  pompe_clairiere["Pompe de la clairière ⚠️"]
  td_pompe_clairiere_c01 --> pompe_clairiere
```
