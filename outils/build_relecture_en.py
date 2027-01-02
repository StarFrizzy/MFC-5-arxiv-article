"""Fills the main file of the project with Documents 0, 1 and 4 (English version).

English counterpart of outils/build_relecture.py, which runs it after the French
version. Output: mfc_arxiv_article_relecture.tex, pushed to GitHub so that Overleaf
compiles it; if it already exists, the old one is kept as
mfc_arxiv_article_relecture_ancien.tex. Reference copies of the copied passages go to
outils/reference_en/ (checked by: python3 outils/verifier_blocs.py en).

Usage, from the root of MFC-5-arxiv-article:
    python3 outils/build_relecture_en.py <clones_folder>
"""
import os
import re
import shutil
import subprocess
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
REF = os.path.join(ICI, 'reference_en')
SORTIE = os.path.join(RACINE, 'mfc_arxiv_article_relecture.tex')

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


d0 = lire(D0, 'mfc_0_geometric_framework.tex')
d1 = lire(D1, 'mfc_1_notations.tex')
d4 = lire(D4, 'mfc_4_asymptotic_theorem.tex')
principal = lire(RACINE, 'mfc_5_arxiv_article.tex')
source = {'0': 'Document 0, commit ' + commit(D0), '1': 'Document 1, commit ' + commit(D1),
          '4': 'Document 4, commit ' + commit(D4)}
blocs = {}
RENVOI = r'Documents?~[0-9]|Subsections?~[0-9][0-9.]*[0-9]|Sections?~[0-9]|Theorem~[0-9]'


def bloc(nom, texte):
    texte = re.sub(r'\n(\\clearpage\n)+', '\n', '\n' + texte).strip('\n') + '\n'
    # Renvois restés en toutes lettres : signalés dans la console, et entourés de \mfcrenvoi (surlignés avec marques).
    lignes = texte.split('\n')
    for k, l in enumerate(lignes):
        if l.lstrip().startswith(('\\section', '\\subsection', '\\subsubsection', '%')):
            continue
        for m in re.finditer(RENVOI, l):
            print('Hard reference:', nom, '-', m.group(0))
        lignes[k] = re.sub(RENVOI, lambda m: r'\mfcrenvoi{' + m.group(0) + '}', l)
    texte = '\n'.join(lignes)
    blocs[nom] = texte
    return ('%%% DEBUT ' + nom + ' (' + source[nom[0]] + ')\n' + texte + '%%% FIN ' + nom + '\n')


# ---------- Document 1: notations ----------
notations = bloc('1-notations', entre(d1, 'Notations introduced in the description',
                                      r'\end{document}'))

# ---------- Document 0 ----------
socle = bloc('0-socle', changer(
    entre(d0, r'\section{Constructions on the geometric framework}', r'\section{Examples of constructions}'),
    (r'\section{Constructions on the geometric framework}',
     r'\subsection{Constructions on the geometric framework}\label{sec:socle}', 1)))
fonctionnelle = bloc('0-fonctionnelle', changer(
    entre(d0, r'\section{Functional associated with a construction}', r'\begin{thebibliography}'),
    (r'\section{Functional associated with a construction}',
     r'\subsection{Functional associated with a construction}\label{sec:fonctionnelle}', 1)))


# ---------- Document 4 ----------
TH = [(r'proposition of Subsection~2.1', r'proposition of Subsection~\ref{sec:th-limite}')]


def th(t):
    for a, b in TH:
        t = t.replace(a, b)
    return t


prolegomenes = bloc('4-prolegomenes', changer(
    th(entre(d4, r'\section{Prolegomena: Symbolic shapes}', r'\section{Characterization}')),
    (r'\section{Prolegomena: Symbolic shapes}',
     r'\subsection{Prolegomena: Symbolic shapes}\label{sec:prolegomenes}', 1),
))


theoremes = changer(
    th(entre(d4, r'\section{Characterization}', r'\section*{Appendix: visualizations')),
    (r'\section{Characterization}' + '\n', '', 1),
    (r'\subsection{Limit}', r'\subsection{Limit}\label{sec:th-limite}', 1),
    (r'\subsection{The characterization theorem}', r'\subsection{The characterization theorem}\label{sec:th-caract}', 1),
    (r'\begin{proposition}' + '\n' + r'For every construction', r'\begin{proposition}\label{thm:limite}' + '\n' + r'For every construction', 1),
    (r'\begin{theorem}' + '\n', r'\begin{theorem}\label{thm:caracterisation}' + '\n', 1),
    ('(Subsection~2.1)', r'(Subsection~\ref{sec:th-limite})', 1),
    ('Subsection~2.2)', r'Subsection~\ref{sec:th-caract})', 4),
    ('By the theorems of Section~2,', r'By the theorems of Section~\ref{sec:theoremes},', 1))
theoremes = bloc('4-theoremes', theoremes)

annexe = changer(
    th(entre(d4, r'\section*{Appendix: visualizations', r'\begin{thebibliography}')),
    (r'opposite side (Subsection~2.1)', r'opposite side (Subsection~\ref{sec:th-limite})', 1),
    (r'Ellipses of fixed shape (Subsection~2.2)', r'Ellipses of fixed shape (Subsection~\ref{sec:th-caract})', 1),
    (r'area, Subsection~2.2)', r'area, Subsection~\ref{sec:th-caract})', 2)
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
    (r'\section{Two reference constructions}',
     r'\section{Two reference constructions}\label{sec:reference}', 1),
    (r'\subsection{Circular construction}', r'\subsection{Circular construction}\label{sec:circulaire}', 1),
    (r'\subsection{Elliptic construction}', r'\subsection{Elliptic construction}\label{sec:elliptique}', 1),
    (r'\subsection{Common limit}', r'\subsection{Common limit}\label{sec:limite-commune}', 1),
    (attente('Notation'), '\\section{Notation}\n\n' + notations, 1),
    (attente('Constructions and associated functional'),
     '\\section{Constructions and associated functional}\n\n' + socle + '\n' + fonctionnelle, 1),
    (attente('Characterization') + '\n', '\n'.join([
        r'\section{Characterization}\label{sec:theoremes}', '', prolegomenes, theoremes]), 1),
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
        print('Missing figure:', nom)
print('Written:', SORTIE, '-', len(blocs), 'passages copied')
