"""Remplit le fichier principal du projet avec les documents 0, 1 et 4 (français, puis anglais).

Après la version française, lance outils/build_relecture_en.py, qui produit la version
anglaise mfc_arxiv_article_relecture.tex (passages de référence dans outils/reference_en/).

Le fichier produit, mfc_arxiv_article_relecture_fr.tex, est poussé sur GitHub pour qu'Overleaf le compile. S'il
existe déjà, l'ancien est gardé sous le nom mfc_arxiv_article_relecture_fr_ancien.tex.

Usage, depuis la racine de MFC-5-arxiv-article :
    python3 outils/build_relecture.py <dossier_des_clones>
où <dossier_des_clones> contient les clones de MFC-0-geometric-framework,
MFC-1-notations et MFC-4-asymptotic-theorem.

Le fichier produit est une copie de mfc_5_arxiv_article_fr.tex dont les sections en
attente (1, 2, 4 et 5) sont remplies. Chaque passage copié est encadré par deux
balises (%%% DEBUT nom / %%% FIN nom) et enregistré dans outils/reference/, ce qui
permet à outils/verifier_blocs.py de signaler toute modification.

Les seuls changements apportés aux passages copiés sont ceux qu'impose la réunion :
niveau des titres, étiquettes, et renvois (« document~0, section~1 », « théorème~1 »...)
remplacés par des \\ref. Ils sont tous écrits ci-dessous ; le script s'arrête si l'un
d'eux ne trouve pas exactement le texte attendu.
"""
import os
import re
import shutil
import subprocess
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
REF = os.path.join(ICI, 'reference')
SORTIE = os.path.join(RACINE, 'mfc_arxiv_article_relecture_fr.tex')

if len(sys.argv) != 2:
    raise SystemExit(__doc__)
D0, D1, D4 = (os.path.join(sys.argv[1], n) for n in
              ('MFC-0-geometric-framework', 'MFC-1-notations', 'MFC-4-asymptotic-theorem'))


def lire(*p):
    with open(os.path.join(*p), encoding='utf-8') as f:
        return f.read()


def commit(d):
    return subprocess.run(['git', '-C', d, 'rev-parse', '--short', 'HEAD'],
                          capture_output=True, text=True, check=True).stdout.strip()


def entre(t, debut, fin):
    """Texte de t qui va de debut (compris) à fin (non compris)."""
    if t.count(debut) != 1:
        raise SystemExit('Début introuvable ou multiple : ' + debut)
    i = t.index(debut)
    j = t.find(fin, i + len(debut))
    if j < 0:
        raise SystemExit('Fin introuvable : ' + fin)
    return t[i:j]


def changer(t, *couples):
    """Remplacements (ancien, nouveau, nombre attendu)."""
    for ancien, nouveau, n in couples:
        if t.count(ancien) != n:
            raise SystemExit('%d occurrence(s) au lieu de %d : %s' % (t.count(ancien), n, ancien))
        t = t.replace(ancien, nouveau)
    return t


d0 = lire(D0, 'mfc_0_geometric_framework_fr.tex')
d1 = lire(D1, 'mfc_1_notations_fr.tex')
d4 = lire(D4, 'mfc_4_asymptotic_theorem_fr.tex')
principal = lire(RACINE, 'mfc_5_arxiv_article_fr.tex')
source = {'0': 'document 0, commit ' + commit(D0), '1': 'document 1, commit ' + commit(D1),
          '4': 'document 4, commit ' + commit(D4)}
blocs = {}
RENVOI = r'documents?~[0-9]|sous-sections?~[0-9][0-9.]*[0-9]|sections?~[0-9]|théorème~[0-9]'


def bloc(nom, texte):
    texte = re.sub(r'\n(\\clearpage\n)+', '\n', '\n' + texte).strip('\n') + '\n'
    # Renvois restés en toutes lettres : signalés dans la console, et entourés de \mfcrenvoi (surlignés avec marques).
    lignes = texte.split('\n')
    for k, l in enumerate(lignes):
        if l.lstrip().startswith(('\\section', '\\subsection', '\\subsubsection', '%')):
            continue
        for m in re.finditer(RENVOI, l):
            print('Renvoi en dur :', nom, '-', m.group(0))
        lignes[k] = re.sub(RENVOI, lambda m: r'\mfcrenvoi{' + m.group(0) + '}', l)
    texte = '\n'.join(lignes)
    blocs[nom] = texte
    return ('%%% DEBUT ' + nom + ' (' + source[nom[0]] + ')\n' + texte + '%%% FIN ' + nom + '\n')


# ---------- Document 1 : notations ----------
notations = bloc('1-notations', entre(d1, 'Notations introduites dans la description',
                                      r'\end{document}'))

# ---------- Document 0 ----------
socle = bloc('0-socle', changer(
    entre(d0, r'\section{Constructions sur le socle géométrique}', r'\section{Exemples de constructions}'),
    (r'\section{Constructions sur le socle géométrique}',
     r'\subsection{Constructions sur le socle géométrique}\label{sec:socle}', 1)))
fonctionnelle = bloc('0-fonctionnelle', changer(
    entre(d0, r'\section{Fonctionnelle associée à une construction}', r'\begin{thebibliography}'),
    (r'\section{Fonctionnelle associée à une construction}',
     r'\subsection{Fonctionnelle associée à une construction}\label{sec:fonctionnelle}', 1)))


# ---------- Document 4 ----------
TH = [(r'proposition de la sous-section~2.1', r'proposition de la sous-section~\ref{sec:th-limite}')]


def th(t):
    for a, b in TH:
        t = t.replace(a, b)
    return t


prolegomenes = bloc('4-prolegomenes', changer(
    th(entre(d4, r'\section{Prolégomènes~: Formes symboliques}', r'\section{Caractérisation}')),
    (r'\section{Prolégomènes~: Formes symboliques}',
     r'\subsection{Prolégomènes~: Formes symboliques}\label{sec:prolegomenes}', 1),
))


theoremes = changer(
    th(entre(d4, r'\section{Caractérisation}', r'\section*{Annexe~: visualisations')),
    (r'\section{Caractérisation}' + '\n', '', 1),
    (r'\subsection{Limite}', r'\subsection{Limite}\label{sec:th-limite}', 1),
    (r'\subsection{Le théorème de caractérisation}', r'\subsection{Le théorème de caractérisation}\label{sec:th-caract}', 1),
    (r'\begin{proposition}' + '\n' + r'Pour toute construction', r'\begin{proposition}\label{thm:limite}' + '\n' + r'Pour toute construction', 1),
    (r'\begin{theorem}' + '\n', r'\begin{theorem}\label{thm:caracterisation}' + '\n', 1),
    ('(sous-section~2.1)', r'(sous-section~\ref{sec:th-limite})', 1),
    ('sous-section~2.2)', r'sous-section~\ref{sec:th-caract})', 4),
    ("D'après les théorèmes de la section~2,", r"D'après les théorèmes de la section~\ref{sec:theoremes},", 1))
theoremes = bloc('4-theoremes', theoremes)

annexe = changer(
    th(entre(d4, r'\section*{Annexe~: visualisations', r'\begin{thebibliography}')),
    (r'opposé (sous-section~2.1)', r'opposé (sous-section~\ref{sec:th-limite})', 1),
    (r'fixe (sous-section~2.2)', r'fixe (sous-section~\ref{sec:th-caract})', 1),
    (r'constante, sous-section~2.2)', r'constante, sous-section~\ref{sec:th-caract})', 2)
    )
annexe = bloc('4-annexe', annexe)

b0 = entre(d0, r'\begin{thebibliography}', r'\end{thebibliography}')
b4 = entre(d4, r'\begin{thebibliography}{9}', r'\end{thebibliography}').replace(r'\begin{thebibliography}{9}' + '\n', '')
# Entrées propres au fichier principal : retirées de sa fin et ajoutées après celles des documents 0 et 4.
m = re.search(r'\n(%[^\n]*\n)*\\begin\{thebibliography\}\{9\}\n(.*?)\\end\{thebibliography\}\n', principal, re.S)
propres = m.group(2) if m else ''
if m:
    principal = principal[:m.start()] + '\n' + principal[m.end():]
# Texte du fichier principal sous la section Conclusion : la conclusion propre à l'article.
m = re.search(r'(\\section\{Conclusion\}\n)(.*?)(\\end\{document\})', principal, re.S)
fin_conclusion = m.group(2).strip() if m else ''
if fin_conclusion:
    principal = principal[:m.start(2)] + '\n' + principal[m.end(2):]
biblio = '@@BIBLIO@@\n'  # remplie après l'assemblage, dans l'ordre des citations


def entrees(t, src):
    """Entrées \\bibitem de t : liste de (clé, source, texte de l'entrée)."""
    t = re.sub(r'\\begin\{thebibliography\}\{[^}]*\}\n?', '', t)
    morceaux = re.split(r'(?=\\bibitem\{)', t)
    return [(re.match(r'\\bibitem\{([^}]*)\}', m).group(1), src, m.rstrip('\n') + '\n')
            for m in morceaux if m.startswith('\\bibitem')]


def ordonner(tex, liste):
    """Range les entrées dans l'ordre de leur première citation dans tex ; les autres à la fin."""
    ordre = []
    for m in re.finditer(r'\\cite(?:\[[^\]]*\])?\{([^}]*)\}', tex[:tex.index('@@BIBLIO@@')]):
        for k in m.group(1).split(','):
            k = k.strip()
            if k not in ordre:
                ordre.append(k)
    rang = {k: i for i, k in enumerate(ordre)}
    return sorted(liste, key=lambda e: rang.get(e[0], len(ordre)))


# ---------- Remplissage du fichier principal ----------
def attente(titre):
    """Titre d'une section vide du fichier principal."""
    t = r'\section{' + titre + '}'
    principal.index(t)
    return t


preambule = '\n'.join(l for l in d4[:d4.index(r'\begin{document}')].split('\n')
                      if l.startswith((r'\newtheorem', r'\theoremstyle', r'\renewcommand{\mfgdraftlabel}')))
# Fichier principal : avec marques. Fichier _sans_marques : définit \mfcsansmarques puis charge le principal.
# Sans marques : pas de marge Brouillon / Travail en cours, notes d'édition sans marque (liste de fin gardée),
# renvois en dur non surlignés.
SANS_MARQUE_NOTE = (r'\makeatletter' '\n'
    r'\renewcommand{\editnote}[1]{\stepcounter{mfgeditnote}%' '\n'
    r'  \expandafter\g@addto@macro\expandafter\mfg@editnotes\expandafter{%' '\n'
    r'    \expandafter\mfg@noteitem\expandafter{\the\value{mfgeditnote}}{#1}}}' '\n'
    r'\makeatother')

INTERRUPTEUR = ('\\ifdefined\\mfcsansmarques\n'
    '\\renewenvironment{inprogress}{}{}\n\\renewenvironment{indraft}{}{}\n'
    + SANS_MARQUE_NOTE + '\n\\newcommand{\\mfcrenvoi}[1]{#1}\n'
    '\\else\n\\newcommand{\\mfcrenvoi}[1]{\\colorbox{yellow}{#1}}\n\\fi')

tex = changer(
    principal,
    (r'\input{mfc_preamble}', '\\input{mfc_preamble}\n\\input{mfc_draft}\n' + INTERRUPTEUR, 1),
    (r'\begin{document}', preambule + '\n\n\\begin{document}', 1),
    (r'\section{Deux constructions de référence}',
     r'\section{Deux constructions de référence}\label{sec:reference}', 1),
    (r'\subsection{Construction circulaire}', r'\subsection{Construction circulaire}\label{sec:circulaire}', 1),
    (r'\subsection{Construction elliptique}', r'\subsection{Construction elliptique}\label{sec:elliptique}', 1),
    (r'\subsection{Limite commune}', r'\subsection{Limite commune}\label{sec:limite-commune}', 1),
    (attente('Notations'), '\\section{Notations}\n\n' + notations, 1),
    (attente('Constructions et fonctionnelle associée'),
     '\\section{Constructions et fonctionnelle associée}\n\n' + socle + '\n' + fonctionnelle, 1),
    (attente('Caractérisation') + '\n', '\n'.join([
        r'\section{Caractérisation}\label{sec:theoremes}', '', prolegomenes, theoremes]), 1),
    (attente('Conclusion'), '\\section{Conclusion}\n\n' + fin_conclusion + '\n\n\\clearpage\n' + annexe + '\n\\clearpage\n' + biblio
     + '\n\\printeditnotes', 1))


# Bibliographie dans l'ordre des citations ; chaque entrée recopiée d'un document forme un passage contrôlé.
liste = ordonner(tex, entrees(b0, '0') + entrees(b4, '4') + entrees(propres, 'p'))
biblio = '\\begin{thebibliography}{9}\n'
for cle, src, texte in liste:
    biblio += texte if src == 'p' else bloc(src + '-bib-' + cle, texte)
biblio += '\\end{thebibliography}\n'
tex = tex.replace('@@BIBLIO@@\n', biblio, 1)

shutil.rmtree(REF, ignore_errors=True)  # retire les passages de références périmés
os.makedirs(REF)
for nom, texte in blocs.items():
    with open(os.path.join(REF, nom + '.tex'), 'w', encoding='utf-8') as f:
        f.write(texte)
if os.path.exists(SORTIE):
    os.replace(SORTIE, SORTIE.replace('.tex', '_ancien.tex'))
with open(SORTIE, 'w', encoding='utf-8') as f:
    f.write(tex)
with open(SORTIE.replace('.tex', '_sans_marques.tex'), 'w', encoding='utf-8') as f:
    f.write('\\def\\mfcsansmarques{}\n\\input{' + os.path.basename(SORTIE)[:-4] + '}\n')
shutil.copy(os.path.join(D4, 'mfc_draft.tex'), RACINE)

# Figures citées par le document, copiées depuis les dépôts 0 et 4.
for nom in sorted(set(re.findall(r'\\IfFileExists\{figures/([^}]*)\}', tex))):
    for d in (D0, D4):
        if os.path.exists(os.path.join(d, 'figures', nom)):
            os.makedirs(os.path.dirname(os.path.join(RACINE, 'figures', nom)), exist_ok=True)
            shutil.copy(os.path.join(d, 'figures', nom), os.path.join(RACINE, 'figures', nom))
            break
    else:
        print('Figure absente :', nom)
print('Écrit :', SORTIE, '-', len(blocs), 'passages copiés')

# Version anglaise
subprocess.run([sys.executable, os.path.join(ICI, 'build_relecture_en.py'), sys.argv[1]], check=True)
