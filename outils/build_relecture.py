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


def bloc(nom, texte):
    texte = re.sub(r'\n(\\clearpage\n)+', '\n', '\n' + texte).strip('\n') + '\n'
    blocs[nom] = texte
    return ('%%% DEBUT ' + nom + ' (' + source[nom[0]] + ')\n' + texte + '%%% FIN ' + nom + '\n')


# ---------- Document 1 : notations ----------
notations = bloc('1-notations', entre(d1, r'\subsection{Constructions et fonctionnelle associée}',
                                      r'\end{document}'))

# Notations de la construction elliptique (absentes du document 1)
notations += r'''
\subsection{Construction elliptique}

Notations propres à la construction elliptique.

\begin{center}
\renewcommand{\arraystretch}{1.3}
\begin{tabular}{@{}l p{0.62\textwidth}@{}}
\hline
Notation & Signification \\
\hline
$\mathcal{M}(T,\lambda)$ & Fonctionnelle $\mathcal{F}(T,\lambda)$ de la construction elliptique \\
$\varphi_A(\lambda)$ & $\varphi_A(\lambda) = A'B + A'C$, longueur du grand axe de l'ellipse $K_A(\lambda)$, de foyers $B$ et~$C$ \\
\hline
\end{tabular}
\end{center}
'''

# ---------- Document 0 ----------
socle = bloc('0-socle', changer(
    entre(d0, r'\section{Constructions sur le socle géométrique}', r'\section{Exemples de constructions}'),
    (r'\section{Constructions sur le socle géométrique}',
     r'\subsection{Constructions sur le socle géométrique}\label{sec:socle}', 1)))
fonctionnelle = bloc('0-fonctionnelle', changer(
    entre(d0, r'\section{Fonctionnelle associée à une construction}', r'\begin{thebibliography}'),
    (r'\section{Fonctionnelle associée à une construction}',
     r'\subsection{Fonctionnelle associée à une construction}\label{sec:fonctionnelle}', 1)))

repere = bloc('0-repere', changer(
    entre(d0, 'Dans toute cette section, on prend $O$ comme origine', r'\subsection{Construction circulaire}'),
    ('Dans toute cette section', 'Dans toute cette sous-section', 1),
    ('sous-section~2.1', r'sous-section~\ref{sec:circulaire}', 1)))
carres = bloc('0-carres-cote', changer(
    entre(d0, r'\subsection{Carrés parallèles au côté opposé}', r'\subsection{Ellipses de forme fixe}'),
    (r'\subsection{Carrés parallèles au côté opposé}',
     r'\subsubsection{Carrés parallèles au côté opposé}\label{sec:carres-cote}', 1)))
ellipses = bloc('0-ellipses-fixes', changer(
    entre(d0, r'\subsection{Ellipses de forme fixe}', r'\subsection{Carrés orientés par'),
    (r'\subsection{Ellipses de forme fixe}',
     r'\subsubsection{Ellipses de forme fixe}\label{sec:ellipses-fixes}', 1)))
carres_oa = bloc('0-carres-oa', changer(
    entre(d0, r'\subsection{Carrés orientés par', r'\subsection{Constructions par un convexe'),
    (r'\subsection{Carrés orientés par', r'\subsubsection{Carrés orientés par', 1),
    ('{(OA)}}\n', '{(OA)}}\\label{sec:carres-oa}\n', 1)))
# Famille des constructions par un convexe K0 orientées par (OX) : utilisée par la
# proposition « Forme symbolique », le corollaire et l'encart de compensation.
famille = bloc('0-famille-K0', changer(
    entre(d0, r'\subsection{Constructions par un convexe', r'\subsection{Ellipses orientées par'),
    (r'\subsection{Constructions par un convexe',
     r'\subsubsection{Constructions par un convexe', 1),
    ('{(OX)}}\n', '{(OX)}}\\label{sec:famille-K0}\n', 1),
    ('de la sous-section~2.5 en sont', r'de la sous-section~\ref{sec:carres-oa} en sont', 1)))
ellipses_oa = bloc('0-ellipses-oa', changer(
    entre(d0, r'\subsection{Ellipses orientées par', r'\section{Fonctionnelle associée à une construction}'),
    (r'\subsection{Ellipses orientées par', r'\subsubsection{Ellipses orientées par', 1),
    ('de forme fixe}\n', 'de forme fixe}\\label{sec:ellipses-oa}\n', 1),
    ('(sous-section~2.5)', r'(sous-section~\ref{sec:carres-oa})', 1),
    ('de la sous-section~2.6 dans', r'de la sous-section~\ref{sec:famille-K0} dans', 1)))

# ---------- Document 4 ----------
TH = [(r'théorème~1', r'théorème~\ref{thm:limite}'), (r'théorème~2', r'théorème~\ref{thm:caracterisation}')]


def th(t):
    for a, b in TH:
        t = t.replace(a, b)
    return t


prolegomenes = bloc('4-prolegomenes', changer(
    th(entre(d4, r'\section{Prolégomènes~: Formes symboliques}', r'\section{Variante à dénominateur unique}')),
    (r'\section{Prolégomènes~: Formes symboliques}',
     r'\subsection{Prolégomènes~: Formes symboliques}\label{sec:prolegomenes}', 1),
    ('(document~2)', r'(sous-section~\ref{sec:circulaire})', 1),
    ('(document~3)', r'(sous-section~\ref{sec:elliptique})', 1),
    ('définies dans le\ndocument~0, sous-section~2.6.', 'définies dans la\nsous-section~\\ref{sec:famille-K0}.', 1)))

variante = bloc('4-variante', changer(
    th(entre(d4, r'\section{Variante à dénominateur unique}', r'\section{Théorèmes asymptotiques}')),
    (r'\section{Variante à dénominateur unique}',
     r'\subsection{Variante à dénominateur unique}\label{sec:variante}', 1),
    (r'\subsection{Symétrie et disque commun}',
     r'\subsubsection{Symétrie et disque commun}\label{sec:disque-commun}', 1),
    (r'\subsection{Aire de la réunion des couronnes}',
     r'\subsubsection{Aire de la réunion des couronnes}\label{sec:reunion}', 1),
    (r"\subsection{La fonctionnelle $\mathcal{F}'$}",
     r"\subsubsection{La fonctionnelle $\mathcal{F}'$}\label{sec:fprime}", 1),
    ('(document~0, section~1)', r'(sous-section~\ref{sec:socle})', 1),
    ('lemme de la section~1', r'lemme de la sous-section~\ref{sec:prolegomenes}', 1),
    ('sous-section~2.1', r'sous-section~\ref{sec:disque-commun}', 2),
    ('sous-section~2.2, le dénominateur', r'sous-section~\ref{sec:reunion}, le dénominateur', 1),
    ("D'après le document~2", r"D'après la sous-section~\ref{sec:limite-commune}", 1)))

theoremes = changer(
    th(entre(d4, r'\section{Théorèmes asymptotiques}', r'\section{Conclusion}')),
    (r'\section{Théorèmes asymptotiques}' + '\n', '', 1),
    (r'\subsection{Limite}', r'\subsection{Limite}\label{sec:th-limite}', 1),
    (r'\subsection{Caractérisation}', r'\subsection{Caractérisation}\label{sec:th-caract}', 1),
    (r'\subsection{Aire constante}', r'\subsection{Aire constante}\label{sec:aire-constante}', 1),
    (r'\begin{theorem}[Limite]', r'\begin{theorem}[Limite]\label{thm:limite}', 1),
    (r'\begin{theorem}[Caractérisation]', r'\begin{theorem}[Caractérisation]\label{thm:caracterisation}', 1),
    ('Les trois constructions des encadrés de cette section sont définies dans le document~0,\n'
     'section~2 (\\emph{Exemples de constructions}), avec le repère',
     'Les carrés parallèles au côté opposé et les ellipses de forme fixe sont définis dans la\n'
     'sous-section~\\ref{sec:exemples}, avec le repère', 1),
    ('dans le document~2 ne fait intervenir', r'à la section~\ref{sec:reference} ne fait intervenir', 1),
    ('dans le document~0, sous-section~2.3 (', r'dans la sous-section~\ref{sec:carres-cote} (', 1),
    ('dans le document~0, sous-section~2.4 (', r'dans la sous-section~\ref{sec:ellipses-fixes} (', 1),
    ('dans le document~0, sous-section~2.5 (', r'dans la sous-section~\ref{sec:carres-oa} (', 1),
    ('dans le document~0, sous-section~2.7 (', r'dans la sous-section~\ref{sec:ellipses-oa} (', 1),
    ('du document~0, section~2.', r'de la sous-section~\ref{sec:exemples}.', 1),
    ("D'après le document~2", r"D'après la sous-section~\ref{sec:limite-commune}", 1),
    ('(document~3)', "(voir l'annexe)", 1),
    ('(sous-section~3.1)', r'(sous-section~\ref{sec:th-limite})', 1),
    ('sous-section~3.2)', r'sous-section~\ref{sec:th-caract})', 3),
    ("D'après les théorèmes de la section~3,", r"D'après les théorèmes de la section~\ref{sec:theoremes},", 1),
    ('(document~0,\nsous-section~2.6)', r'(sous-section~\ref{sec:famille-K0})', 2),
    ('(sous-section~3.3) donne directement', r'(sous-section~\ref{sec:aire-constante}) donne directement', 1))
theoremes = bloc('4-theoremes', theoremes)

conclusion = bloc('4-conclusion', changer(
    th(entre(d4, r'\section{Conclusion}', r'\section*{Annexe~: visualisations')),
    (r'\section{Conclusion}' + '\n', '', 1),
    ('section~3 conduisent', r'section~\ref{sec:theoremes} conduisent', 1),
    ('(remarque, sous-sections~3.1 et~3.2)',
     r'(remarque de la sous-section~\ref{sec:th-caract})', 1),
    ('le document~0 et dans le présent document', 'le présent document', 1)))

annexe = changer(
    th(entre(d4, r'\section*{Annexe~: visualisations', r'\begin{thebibliography}')),
    ('(section~1)', r'(sous-section~\ref{sec:prolegomenes})', 1),
    (r'opposé (sous-section~3.1)', r'opposé (sous-section~\ref{sec:carres-cote})', 1),
    (r'fixe (sous-section~3.2)', r'fixe (sous-section~\ref{sec:ellipses-fixes})', 1),
    (r'$(OA)$ (sous-section~3.3)', r'$(OA)$ (sous-section~\ref{sec:carres-oa})', 1),
    (r'$(OA)$ de forme fixe (sous-section~3.3)', r'$(OA)$ de forme fixe (sous-section~\ref{sec:ellipses-oa})', 1)
    )
annexe = bloc('4-annexe', annexe)

b0 = entre(d0, r'\begin{thebibliography}', r'\end{thebibliography}')
b4 = entre(d4, r'\begin{thebibliography}{9}', r'\end{thebibliography}').replace(r'\begin{thebibliography}{9}' + '\n', '')
biblio = bloc('0-bibliographie', b0) + bloc('4-bibliographie', b4) + r'\end{thebibliography}' + '\n'


# ---------- Remplissage du fichier principal ----------
def attente(titre):
    """Titre d'une section vide du fichier principal."""
    t = r'\section{' + titre + '}'
    principal.index(t)
    return t


preambule = '\n'.join(l for l in d4[:d4.index(r'\begin{document}')].split('\n')
                      if l.startswith((r'\newtheorem', r'\theoremstyle', r'\renewcommand{\mfgdraftlabel}')))
tex = changer(
    principal,
    (r'\input{mfc_preamble}', '\\input{mfc_preamble}\n\\input{mfc_draft}', 1),
    (r'\begin{document}', '% Environnements du document 4\n' + preambule + '\n\n\\begin{document}', 1),
    ("% Plan de l'article (29/12/2026). Seule la section 3 est rédigée ; les sections vides\n"
     "% sont remplies par outils/build_relecture.py.\n",
     '% Les passages entre %%% DEBUT et %%% FIN viennent des documents 0, 1 et 4.\n'
     '% Contrôle : python3 outils/verifier_blocs.py\n', 1),
    (r'\section{Deux constructions de référence}',
     r'\section{Deux constructions de référence}\label{sec:reference}', 1),
    (r'\subsection{Construction circulaire}', r'\subsection{Construction circulaire}\label{sec:circulaire}', 1),
    (r'\subsection{Construction elliptique}', r'\subsection{Construction elliptique}\label{sec:elliptique}', 1),
    (r'\subsection{Limite commune}', r'\subsection{Limite commune}\label{sec:limite-commune}', 1),
    (attente('Notations'), '\\section{Notations}\n\n' + notations, 1),
    (attente('Constructions et fonctionnelle associée'),
     '\\section{Constructions et fonctionnelle associée}\n\n' + socle + '\n' + fonctionnelle, 1),
    (attente('Théorèmes asymptotiques'), '\n'.join([
        r'\section{Théorèmes asymptotiques}\label{sec:theoremes}', '', prolegomenes,
        r'\subsection{Exemples et contre-exemples du théorème}\label{sec:exemples}', '',
        repere, carres, ellipses, carres_oa, famille, ellipses_oa, variante, theoremes]), 1),
    (attente('Conclusion'), '\\section{Conclusion}\n\n' + conclusion + '\n' + annexe + '\n' + biblio
     + '\n\\printeditnotes\n\n\\clearpage\n\\renewcommand{\\contentsname}{Table des matières}\n\\tableofcontents', 1))

for motif in (r'documents?~[0-9]', r'sections?~[0-9]', r'théorème~[0-9]'):
    for m in re.finditer(motif, tex):
        print('Renvoi en dur conservé :', ' '.join(tex[max(0, m.start() - 50):m.end() + 30].split()))

shutil.rmtree(REF, ignore_errors=True)  # retire les passages de références périmés
os.makedirs(REF)
for nom, texte in blocs.items():
    with open(os.path.join(REF, nom + '.tex'), 'w', encoding='utf-8') as f:
        f.write(texte)
if os.path.exists(SORTIE):
    os.replace(SORTIE, SORTIE.replace('.tex', '_ancien.tex'))
with open(SORTIE, 'w', encoding='utf-8') as f:
    f.write(tex)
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
