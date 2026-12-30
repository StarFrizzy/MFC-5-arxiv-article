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


def bloc(nom, texte):
    texte = re.sub(r'\n(\\clearpage\n)+', '\n', '\n' + texte).strip('\n') + '\n'
    blocs[nom] = texte
    return ('%%% DEBUT ' + nom + ' (' + source[nom[0]] + ')\n' + texte + '%%% FIN ' + nom + '\n')


# ---------- Document 1: notations ----------
notations = bloc('1-notations', entre(d1, r'\subsection{Constructions and associated functional}',
                                      r'\end{document}'))

# Notations of the elliptic construction (not in Document 1)
notations += r"""
\subsection{Elliptic construction}

Notations specific to the elliptic construction.

\begin{center}
\renewcommand{\arraystretch}{1.3}
\begin{tabular}{@{}l p{0.62\textwidth}@{}}
\hline
Notation & Meaning \\
\hline
$\mathcal{M}(T,\lambda)$ & Functional $\mathcal{F}(T,\lambda)$ of the elliptic construction \\
$\varphi_A(\lambda)$ & $\varphi_A(\lambda) = A'B + A'C$, length of the major axis of the ellipse $K_A(\lambda)$, with foci $B$ and~$C$ \\
\hline
\end{tabular}
\end{center}
"""

# ---------- Document 0 ----------
socle = bloc('0-socle', changer(
    entre(d0, r'\section{Constructions on the geometric framework}', r'\section{Examples of constructions}'),
    (r'\section{Constructions on the geometric framework}',
     r'\subsection{Constructions on the geometric framework}\label{sec:socle}', 1)))
fonctionnelle = bloc('0-fonctionnelle', changer(
    entre(d0, r'\section{Functional associated with a construction}', r'\begin{thebibliography}'),
    (r'\section{Functional associated with a construction}',
     r'\subsection{Functional associated with a construction}\label{sec:fonctionnelle}', 1)))

repere = bloc('0-repere', changer(
    entre(d0, 'Throughout this section, $O$ is taken as origin', r'\subsection{Circular construction}'),
    ('Throughout this section', 'Throughout this subsection', 1),
    ('(Subsection~2.1)', r'(Subsection~\ref{sec:circulaire})', 1)))
carres = bloc('0-carres-cote', changer(
    entre(d0, r'\subsection{Squares parallel to the opposite side}', r'\subsection{Ellipses of fixed shape}'),
    (r'\subsection{Squares parallel to the opposite side}',
     r'\subsubsection{Squares parallel to the opposite side}\label{sec:carres-cote}', 1)))
ellipses = bloc('0-ellipses-fixes', changer(
    entre(d0, r'\subsection{Ellipses of fixed shape}', r'\subsection{Squares oriented by'),
    (r'\subsection{Ellipses of fixed shape}',
     r'\subsubsection{Ellipses of fixed shape}\label{sec:ellipses-fixes}', 1)))
carres_oa = bloc('0-carres-oa', changer(
    entre(d0, r'\subsection{Squares oriented by', r'\subsection{Constructions by a convex set'),
    (r'\subsection{Squares oriented by', r'\subsubsection{Squares oriented by', 1),
    ('{(OA)}}\n', '{(OA)}}\\label{sec:carres-oa}\n', 1)))
famille = bloc('0-famille-K0', changer(
    entre(d0, r'\subsection{Constructions by a convex set', r'\subsection{Ellipses oriented by'),
    (r'\subsection{Constructions by a convex set', r'\subsubsection{Constructions by a convex set', 1),
    ('{(OX)}}\n', '{(OX)}}\\label{sec:famille-K0}\n', 1),
    ('of Subsection~2.5 are', r'of Subsection~\ref{sec:carres-oa} are', 1)))
ellipses_oa = bloc('0-ellipses-oa', changer(
    entre(d0, r'\subsection{Ellipses oriented by', r'\section{Functional associated with a construction}'),
    (r'\subsection{Ellipses oriented by', r'\subsubsection{Ellipses oriented by', 1),
    ('of fixed shape}\n', 'of fixed shape}\\label{sec:ellipses-oa}\n', 1),
    ('(Subsection~2.5)', r'(Subsection~\ref{sec:carres-oa})', 1),
    ('construction of Subsection~2.6 in', r'construction of Subsection~\ref{sec:famille-K0} in', 1)))

# ---------- Document 4 ----------
TH = [(r'Theorem~1', r'Theorem~\ref{thm:limite}'), (r'Theorem~2', r'Theorem~\ref{thm:caracterisation}')]


def th(t):
    for a, b in TH:
        t = t.replace(a, b)
    return t


prolegomenes = bloc('4-prolegomenes', changer(
    th(entre(d4, r'\section{Prolegomena: Symbolic shapes}', r'\section{Variant with a single denominator}')),
    (r'\section{Prolegomena: Symbolic shapes}',
     r'\subsection{Prolegomena: Symbolic shapes}\label{sec:prolegomenes}', 1),
    ('(Document~2)', r'(Subsection~\ref{sec:circulaire})', 1),
    ('(Document~3)', r'(Subsection~\ref{sec:elliptique})', 1),
    ('defined in\nDocument~0, Subsection~2.6.', 'defined in\nSubsection~\\ref{sec:famille-K0}.', 1)))

variante = bloc('4-variante', changer(
    th(entre(d4, r'\section{Variant with a single denominator}', r'\section{Asymptotic theorems}')),
    (r'\section{Variant with a single denominator}',
     r'\subsection{Variant with a single denominator}\label{sec:variante}', 1),
    (r'\subsection{Symmetry and common disc}',
     r'\subsubsection{Symmetry and common disc}\label{sec:disque-commun}', 1),
    (r'\subsection{Area of the union of the annuli}',
     r'\subsubsection{Area of the union of the annuli}\label{sec:reunion}', 1),
    (r"\subsection{The functional $\mathcal{F}'$}",
     r"\subsubsection{The functional $\mathcal{F}'$}\label{sec:fprime}", 1),
    ('(Document~0, Section~1)', r'(Subsection~\ref{sec:socle})', 1),
    ('lemma of Section~1', r'lemma of Subsection~\ref{sec:prolegomenes}', 1),
    ('Subsection~2.1', r'Subsection~\ref{sec:disque-commun}', 2),
    ('Subsection~2.2, the denominator', r'Subsection~\ref{sec:reunion}, the denominator', 1),
    ('By Document~2', r'By Subsection~\ref{sec:limite-commune}', 1)))

theoremes = changer(
    th(entre(d4, r'\section{Asymptotic theorems}', r'\section{Conclusion}')),
    (r'\section{Asymptotic theorems}' + '\n', '', 1),
    (r'\subsection{Limit}', r'\subsection{Limit}\label{sec:th-limite}', 1),
    (r'\subsection{Characterization}', r'\subsection{Characterization}\label{sec:th-caract}', 1),
    (r'\subsection{Constant area}', r'\subsection{Constant area}\label{sec:aire-constante}', 1),
    (r'\begin{theorem}[Limit]', r'\begin{theorem}[Limit]\label{thm:limite}', 1),
    (r'\begin{theorem}[Characterization]', r'\begin{theorem}[Characterization]\label{thm:caracterisation}', 1),
    ('The three constructions of the boxes of this section are defined in Document~0, Section~2\n'
     '(\\emph{Examples of constructions}), with the frame',
     'Squares parallel to the opposite side and ellipses of fixed shape are defined in\n'
     'Subsection~\\ref{sec:exemples}, with the frame', 1),
    ('computation in Document~2 involves', r'computation in Section~\ref{sec:reference} involves', 1),
    ('in Document~0, Subsection~2.3 (', r'in Subsection~\ref{sec:carres-cote} (', 1),
    ('in Document~0, Subsection~2.4 (', r'in Subsection~\ref{sec:ellipses-fixes} (', 1),
    ('in Document~0, Subsection~2.5 (', r'in Subsection~\ref{sec:carres-oa} (', 1),
    ('in Document~0, Subsection~2.7 (', r'in Subsection~\ref{sec:ellipses-oa} (', 1),
    ('of Document~0, Section~2.', r'of Subsection~\ref{sec:exemples}.', 1),
    ('By Document~2', r'By Subsection~\ref{sec:limite-commune}', 1),
    ('(Document~3)', '(see the appendix)', 1),
    ('(Subsection~3.1)', r'(Subsection~\ref{sec:th-limite})', 1),
    ('Subsection~3.2)', r'Subsection~\ref{sec:th-caract})', 3),
    ('By the theorems of Section~3,', r'By the theorems of Section~\ref{sec:theoremes},', 1),
    ('(Document~0, Subsection~2.6)', r'(Subsection~\ref{sec:famille-K0})', 1),
    ('(Document~0,\nSubsection~2.6)', r'(Subsection~\ref{sec:famille-K0})', 1),
    ('(Subsection~3.3) directly gives', r'(Subsection~\ref{sec:aire-constante}) directly gives', 1))
theoremes = bloc('4-theoremes', theoremes)

conclusion = bloc('4-conclusion', changer(
    th(entre(d4, r'\section{Conclusion}', r'\section*{Appendix: visualizations')),
    (r'\section{Conclusion}' + '\n', '', 1),
    ('The theorems of Section~3', r'The theorems of Section~\ref{sec:theoremes}', 1),
    ('(remark, Subsections~3.1 and~3.2)', r'(remark of Subsection~\ref{sec:th-caract})', 1),
    ('in Document~0 and in\nthe present document', 'in\nthe present document', 1)))

annexe = changer(
    th(entre(d4, r'\section*{Appendix: visualizations', r'\begin{thebibliography}')),
    ('(Section~1)', r'(Subsection~\ref{sec:prolegomenes})', 1),
    (r'opposite side (Subsection~3.1)', r'opposite side (Subsection~\ref{sec:carres-cote})', 1),
    (r'Ellipses of fixed shape (Subsection~3.2)', r'Ellipses of fixed shape (Subsection~\ref{sec:ellipses-fixes})', 1),
    (r'$(OA)$ (Subsection~3.3)', r'$(OA)$ (Subsection~\ref{sec:carres-oa})', 1),
    (r'of fixed shape (Subsection~3.3)', r'of fixed shape (Subsection~\ref{sec:ellipses-oa})', 1)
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
    (r'\begin{document}', '% Environments of Document 4\n' + preambule + '\n\n\\begin{document}', 1),
    ("% Plan of the article (29/12/2026). Only Section 3 is written.\n",
     '% The passages between %%% DEBUT and %%% FIN come from Documents 0, 1 and 4.\n'
     '% Check: python3 outils/verifier_blocs.py en\n', 1),
    (r'\section{Two reference constructions}',
     r'\section{Two reference constructions}\label{sec:reference}', 1),
    (r'\subsection{Circular construction}', r'\subsection{Circular construction}\label{sec:circulaire}', 1),
    (r'\subsection{Elliptic construction}', r'\subsection{Elliptic construction}\label{sec:elliptique}', 1),
    (r'\subsection{Common limit}', r'\subsection{Common limit}\label{sec:limite-commune}', 1),
    (attente('Notation'), '\\section{Notation}\n\n' + notations, 1),
    (attente('Constructions and associated functional'),
     '\\section{Constructions and associated functional}\n\n' + socle + '\n' + fonctionnelle, 1),
    (attente('Asymptotic theorems'), '\n'.join([
        r'\section{Asymptotic theorems}\label{sec:theoremes}', '', prolegomenes,
        r'\subsection{Examples and counterexamples of the theorem}\label{sec:exemples}', '',
        repere, carres, ellipses, carres_oa, famille, ellipses_oa, variante, theoremes]), 1),
    (attente('Conclusion'), '\\section{Conclusion}\n\n' + conclusion + '\n' + annexe + '\n' + biblio
     + '\n\\printeditnotes\n\n\\clearpage\n\\tableofcontents', 1))

for motif in (r'Documents?~[0-9]', r'Sections?~[0-9]', r'Theorem~[0-9]'):
    for m in re.finditer(motif, tex):
        print('Hard reference kept:', ' '.join(tex[max(0, m.start() - 50):m.end() + 30].split()))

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
        print('Missing figure:', nom)
print('Written:', SORTIE, '-', len(blocs), 'passages copied')
