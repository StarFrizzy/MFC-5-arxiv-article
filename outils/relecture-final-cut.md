# Version de relecture final-cut (notations + documents 0 et 4)

Fichier produit le 29/12/2026 : `mfc_final_cut_relecture_fr.pdf` (27 pages, français).
Ce n'est pas un document du projet : il réunit les sources telles qu'elles sont dans les dépôts, sans les modifier, pour une relecture d'ensemble.

## Organisation
- page de titre et résumé du document 0, puis une table des matières commune ;
- « Notations » (contenu du document 1) en tête, sans numéro ni mention de son origine ;
- « Document 0 — Cadre géométrique », puis « Document 4 — Le théorème asymptotique » (annexe comprise), chacun avec sa numérotation propre ;
- pas de saut de page entre les chapitres (un seul, après la table des matières) ;
- bibliographie commune (documents 0 et 4), puis liste des notes d'édition.

## Régénérer
Script : `outils/build_relecture.py`.
1. Cloner MFC-0-geometric-framework, MFC-1-notations et MFC-4-asymptotic-theorem dans un même dossier.
2. `python3 build_relecture.py <dossier_des_clones> <dossier_de_sortie>`
3. Compiler `mfc_final_cut_relecture_fr.tex` avec pdflatex (3 passes).
