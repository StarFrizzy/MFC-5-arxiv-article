# mfc_final_cut_relecture_fr.tex : construction et contrôle

Produit par `outils/build_relecture.py`, depuis la racine du dépôt :
`python3 outils/build_relecture.py <dossier_des_clones>` (clones des dépôts 0, 1 et 4).

Le fichier généré et `outils/reference/` ne sont pas suivis par Git. Une fois la relecture
terminée et tout corrigé, l'auteur renomme le fichier sans « relecture » et le pousse ;
les scripts ne servent alors plus.

## Contenu
Copie de `mfc_5_final_cut_fr.tex`, dont les sections vides sont remplies :
- 1 Notations : document 1, et un tableau pour la construction elliptique ;
- 2 Constructions et fonctionnelle associée : document 0, sections 1 et 3 ;
- 3 Deux constructions de référence : texte du fichier principal, inchangé ;
- 4 Théorèmes asymptotiques : document 4 (sections 1 et 2), et les définitions des carrés
  parallèles au côté opposé, des ellipses de forme fixe et des constructions par un
  convexe K0 orientées par (OX) (document 0, section 2) ;
- 5 Conclusion, annexe et bibliographie : documents 0 et 4.

Laissés de côté :
- constructions circulaire et elliptique du document 0 (déjà dans la section 3) ;
- définitions des carrés orientés par (OA) et des ellipses orientées par (OA) de forme
  fixe, et leurs figures de l'annexe (réservées au document qui réunira les documents
  2 et 3) ; l'encart du document 4 sur les carrés orientés par (OA) est repris tel quel ;
  celui sur les ellipses orientées par (OA) de forme fixe ne l'est pas (en attente de
  décision) ;
- résumés des documents 0, 1 et 4.

Seuls changements dans les passages copiés : niveau des titres, étiquettes et renvois.
Ils sont tous listés dans `build_relecture.py`.

## Contrôle
Les passages copiés sont encadrés par `%%% DEBUT nom` et `%%% FIN nom` (à ne pas toucher).
`python3 outils/verifier_blocs.py` les compare aux originaux de `outils/reference/` et
affiche les lignes modifiées. Il ne change aucun fichier.
