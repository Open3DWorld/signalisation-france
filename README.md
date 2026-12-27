# Signalisation routière française : panneaux et feu tricolore

Pack libre à télécharger pour vos cartes, jeux, maquettes 3D et supports pédagogiques.

![Panneaux et feux en 3D](rendu3d.jpg)

![Marquages et plaques](apercu-marquages.png)

![Les 419 panneaux et panonceaux](apercu.png)

**[Télécharger tout le pack (ZIP)](../../releases/latest)**

| Dossier | Contenu |
|---|---|
| `svg/` | 419 panneaux et panonceaux vectoriels (séries A, AB, AK, B, C, CE, EB, M) |
| `png/` | les mêmes en PNG transparent, 512 px |
| `glb/panneaux/` | les mêmes en 3D : plaque, dos gris et poteau, en mètres |
| `marquages/` | 14 marquages au sol en SVG (cotes en mètres) et PNG |
| `plaques/` | plaques de rue ; `python3 plaque_rue.py "Rue de la Loge"` en crée d'autres |
| `glb/feux/` | feu tricolore de 3,3 m : rouge, orange, vert, éteint |

Les fichiers GLB s'ouvrent dans Blender, Godot, Unity (avec glTFast), Unreal et three.js.

## Licences

Chaque fichier garde la licence de son auteur : la liste complète est dans [CREDITS.md](CREDITS.md).

- Panneaux : série « France road sign » de Wikimedia Commons (CC BY-SA 3.0 ou 4.0, CC0 ou domaine public). Les PNG et GLB dérivés d'un panneau gardent la même licence.
- Feu tricolore : « low poly Europe Traffic Light » de matsi_mus, CC BY 4.0, modifié.
- Marquages et plaques de rue : dessinés par OpenWorld France, CC BY 4.0.
- Scripts `build.py`, `marquages.py`, `plaque_rue.py` : MIT.

Réutilisation commerciale possible, à condition de citer les auteurs et, pour les fichiers CC BY-SA, de partager vos modifications sous la même licence.

## À savoir

- Certains panneaux de services reprennent des logos, qui restent la propriété de leurs titulaires.
- Pour reconstruire le pack : `pip install resvg-py pillow`, puis `python3 build.py`.
- Les dimensions 3D sont indicatives et le pack n'est pas un document réglementaire.
- Il ne couvre pas toute la signalisation française (pas les panneaux de direction des séries D et E ; les marquages sont des représentations simplifiées).
- Les panneaux d'agglomération (EB10, EB20) portent le nom d'exemple du fichier d'origine.

Autres packs : [police, gendarmerie et Armée](https://github.com/Open3DWorld/police-gendarmerie-armee), [voitures](https://github.com/Open3DWorld/voitures-france), [rue](https://github.com/Open3DWorld/rue-francaise), [transports](https://github.com/Open3DWorld/transports-france), [végétation](https://github.com/Open3DWorld/vegetation-sud).

Un projet [OpenWorld France](https://openworldfrance.fr).
