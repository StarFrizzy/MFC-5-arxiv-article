# mfc_arxiv_article_relecture_fr.tex : construction et contrôle

Produit par `outils/build_relecture.py`, depuis la racine du dépôt :
`python3 outils/build_relecture.py <dossier_des_clones>` (clones des dépôts 0, 1 et 4).

Les fichiers générés (`mfc_arxiv_article_relecture.tex` en anglais, par `outils/build_relecture_en.py`, lancé automatiquement, et `mfc_arxiv_article_relecture_fr.tex` en français) sont poussés sur GitHub pour qu'Overleaf les compile ; `outils/reference/` et `outils/reference_en/` ne sont pas suivis par Git. Une fois la relecture
terminée et tout corrigé, l'auteur renomme le fichier sans « relecture » et le pousse ;
les scripts ne servent alors plus.

## Contenu
Copie de `mfc_5_arxiv_article_fr.tex`, dont les sections vides sont remplies :
- 1 Notations : document 1, et un tableau pour la construction elliptique ;
- 2 Constructions et fonctionnelle associée : document 0, sections 1 et 3 ;
- 3 Deux constructions de référence : texte du fichier principal, inchangé ;
- 4 Théorèmes asymptotiques : document 4 (sections 1 à 3) ; la sous-section 4.2 « Exemples
  et contre-exemples du théorème » est écrite dans le fichier principal par l'auteur, le
  programme n'y touche pas ;
- 5 Conclusion, annexe et bibliographie : documents 0 et 4.

Laissés de côté :
- constructions circulaire et elliptique du document 0 (déjà dans la section 3) ;
- résumés des documents 0, 1 et 4.

Seuls changements dans les passages copiés : niveau des titres, étiquettes et renvois.
Ils sont tous listés dans `build_relecture.py`.

## Contrôle
Les passages copiés sont encadrés par `%%% DEBUT nom` et `%%% FIN nom` (à ne pas toucher).
`python3 outils/verifier_blocs.py` les compare aux originaux de `outils/reference/` et
affiche les lignes modifiées. Il ne change aucun fichier.
