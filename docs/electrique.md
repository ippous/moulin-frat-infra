<!-- Fichier généré par tools/build.py — ne pas éditer à la main. -->

# Schéma électrique

Trait plein : alimentation. Pointillé : commande / liaison.

```mermaid
flowchart LR
  bt_selecteur_pompes[["Boîtier sélecteur pompes d'arrosage ⚠️"]]
  td_pompes_arrosage_c01 --> bt_selecteur_pompes
  bt_selecteur_pompes_sel{"commutateur ?A"}
  bt_selecteur_pompes --> bt_selecteur_pompes_sel
  bt_selecteur_pompes_p1("bt-selecteur-pompes-p1<br/>Position pompe 1 — ?A")
  bt_selecteur_pompes_sel --> bt_selecteur_pompes_p1
  bt_selecteur_pompes_p2("bt-selecteur-pompes-p2<br/>Position pompe 2 — ?A")
  bt_selecteur_pompes_sel --> bt_selecteur_pompes_p2
  td_maison[["Tableau principal — maison ⚠️"]]
  td_maison_ag{"interrupteur-differentiel 40A 30mA"}
  td_maison --> td_maison_ag
  td_maison_c01("td-maison-c01<br/>Éclairage RDC — 10A")
  td_maison_ag --> td_maison_c01
  td_maison_c02("td-maison-c02<br/>Prises séjour — 16A")
  td_maison_ag --> td_maison_c02
  td_pompe_clairiere[["Tableau pompe clairière ⚠️"]]
  td_pompe_clairiere_p1{"autre ?A"}
  td_pompe_clairiere --> td_pompe_clairiere_p1
  td_pompe_clairiere_c01("td-pompe-clairiere-c01<br/>Pompe clairière — ?A ⚠️")
  td_pompe_clairiere_p1 --> td_pompe_clairiere_c01
  td_pompes_arrosage[["Commandes pompes d'arrosage ⚠️"]]
  td_pompes_arrosage_p1{"autre ?A"}
  td_pompes_arrosage --> td_pompes_arrosage_p1
  td_pompes_arrosage_c01("td-pompes-arrosage-c01<br/>Départ pompes d'arrosage (vers le boîtier sélecteur) — ?A ⚠️")
  td_pompes_arrosage_p1 --> td_pompes_arrosage_c01
  nabaztags["Lapins Nabaztag (v1 et Nabaztag:tag v2)"]
  raspberry_serveur -.-> nabaztags
  mirror["Lecteur RFID Mir:ror"]
  raspberry_serveur -.-> mirror
  ecran_miroir["Écran miroir"]
  raspberry_serveur -.-> ecran_miroir
  pompe_arrosage_1["Pompe d'arrosage 1"]
  irricall_gsm -.-> pompe_arrosage_1
  pompe_arrosage_2["Pompe d'arrosage 2"]
  irricall_gsm -.-> pompe_arrosage_2
  pompe_arrosage_1["Pompe d'arrosage 1"]
  bt_selecteur_pompes_p1 --> pompe_arrosage_1
  z_local_technique_pompage(["Local technique pompage"])
  pompe_arrosage_1 == eau ==> z_local_technique_pompage
  z_maraichage_citernes(["Citernes souples"])
  z_local_technique_pompage == eau ==> z_maraichage_citernes
  pompe_arrosage_2["Pompe d'arrosage 2"]
  bt_selecteur_pompes_p2 --> pompe_arrosage_2
  z_local_technique_pompage(["Local technique pompage"])
  pompe_arrosage_2 == eau ==> z_local_technique_pompage
  z_maraichage_citernes(["Citernes souples"])
  pompe_clairiere["Pompe de la clairière ⚠️"]
  td_pompe_clairiere_c01 --> pompe_clairiere
```
