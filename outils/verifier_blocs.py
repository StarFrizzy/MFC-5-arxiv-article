"""Signale toute modification des passages venant des documents 0, 1 et 4.

Usage, depuis la racine du dépôt : python3 outils/verifier_blocs.py
Compare chaque passage de mfc_arxiv_article_relecture_fr.tex, entre %%% DEBUT nom et
%%% FIN nom, à l'original de outils/reference/. Ne modifie aucun fichier.
"""
import difflib
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(os.path.dirname(ICI), 'mfc_arxiv_article_relecture_fr.tex'), encoding='utf-8') as f:
    tex = f.read()

ecarts = 0
for fichier in sorted(os.listdir(os.path.join(ICI, 'reference'))):
    nom = fichier[:-len('.tex')]
    with open(os.path.join(ICI, 'reference', fichier), encoding='utf-8') as f:
        original = f.read()
    trouves = re.findall(r'^%%% DEBUT ' + re.escape(nom) + r' .*\n((?:.*\n)*?)%%% FIN ' + re.escape(nom) + r'$',
                         tex, re.M)
    if len(trouves) != 1:
        print('BALISES  ' + nom + ' : balise DEBUT ou FIN absente, abîmée ou en double')
        ecarts += 1
    elif trouves[0] != original:
        print('MODIFIÉ  ' + nom)
        for l in list(difflib.unified_diff(original.split('\n'), trouves[0].split('\n'), n=0, lineterm=''))[2:]:
            print('    ' + l)
        ecarts += 1
    else:
        print('intact   ' + nom)
print('\nAucune modification.' if not ecarts else '\n%d passage(s) à regarder.' % ecarts)
sys.exit(1 if ecarts else 0)
