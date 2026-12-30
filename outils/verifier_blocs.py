"""Signale toute modification des passages venant des documents 0, 1 et 4.

Usage, depuis la racine du dépôt : python3 outils/verifier_blocs.py [en]
Compare chaque passage de mfc_arxiv_article_relecture_fr.tex (ou, avec « en », de
mfc_arxiv_article_relecture.tex), entre %%% DEBUT nom et %%% FIN nom, à l'original de
outils/reference/ (ou outils/reference_en/). Ne modifie aucun fichier.
"""
import difflib
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
EN = sys.argv[1:] == ['en']
REF = os.path.join(ICI, 'reference_en' if EN else 'reference')
with open(os.path.join(os.path.dirname(ICI), 'mfc_arxiv_article_relecture%s.tex' % ('' if EN else '_fr')), encoding='utf-8') as f:
    tex = f.read()

ecarts = 0
for fichier in sorted(os.listdir(REF)):
    nom = fichier[:-len('.tex')]
    with open(os.path.join(REF, fichier), encoding='utf-8') as f:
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
