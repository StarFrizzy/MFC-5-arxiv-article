"""Version de relecture : notations + documents 0 et 4 réunis (français).

Usage, depuis un dossier qui contient les clones des dépôts :
    MFC-0-geometric-framework, MFC-1-notations, MFC-4-asymptotic-theorem
    python3 build_relecture.py <dossier_des_clones> <dossier_de_sortie>
puis compiler <dossier_de_sortie>/mfc_final_cut_relecture_fr.tex (pdflatex, 3 passes).

Contenu produit :
- page de titre et résumé du document 0, puis une table des matières commune ;
- les notations (document 1) en tête, sans numéro ni mention de leur origine ;
- le document 0, puis le document 4 (annexe comprise), chacun avec un titre visible
  et sa numérotation propre (les renvois internes restent justes) ;
- aucun saut de page entre les chapitres, sauf après la table des matières ;
- une bibliographie commune (documents 0 et 4), puis la liste des notes d'édition.
Les sources ne sont pas modifiées.
"""
import os, re, shutil, sys

src, out = sys.argv[1], sys.argv[2]
D0 = os.path.join(src, 'MFC-0-geometric-framework')
D1 = os.path.join(src, 'MFC-1-notations')
D4 = os.path.join(src, 'MFC-4-asymptotic-theorem')


def rd(p):
    return open(p, encoding='utf-8').read().split('\n')


def find(L, s, start=0):
    for i in range(start, len(L)):
        if L[i].startswith(s):
            return i
    raise SystemExit('introuvable : ' + s)


d0 = rd(os.path.join(D0, 'mfc_0_geometric_framework_fr.tex'))
d1 = rd(os.path.join(D1, 'mfc_1_notations_fr.tex'))
d4 = rd(os.path.join(D4, 'mfc_4_asymptotic_theorem_fr.tex'))

b0 = find(d0, r'\begin{document}'); c0 = find(d0, r'\clearpage', b0)
bib0 = find(d0, r'\begin{thebibliography}'); ebib0 = find(d0, r'\end{thebibliography}')
b1 = find(d1, r'\begin{document}'); c1 = find(d1, r'\clearpage', b1); e1 = find(d1, r'\end{document}')
b4 = find(d4, r'\begin{document}'); c4 = find(d4, r'\clearpage', b4)
bib4 = find(d4, r'\begin{thebibliography}'); ebib4 = find(d4, r'\end{thebibliography}')

SUB = r'\mfgsubtitle{Documents 0, 1 et 4 --- version de relecture}'
head = '\n'.join(d0[:b0])
head = re.sub(r'\\mfgsubtitle\{[^}]*\}', lambda m: SUB, head) if r'\mfgsubtitle' in head else head + '\n' + SUB
head += '\n' + r'\renewcommand{\contentsname}{Table des matières}'
th4 = '\n'.join(l for l in d4[:b4] if l.startswith((r'\newtheorem', r'\theoremstyle')))


def nobreak(lines):
    return [l.replace(r'\clearpage', '') for l in lines]


def part(tag, title, lines):
    return '\n'.join([
        r'\setcounter{section}{0}',
        r'\renewcommand{\theHsection}{' + tag + r'.\arabic{section}}',
        r'\bigskip\begin{center}\Large\bfseries ' + title + r'\end{center}\medskip',
        r'\phantomsection\addcontentsline{toc}{section}{\textbf{' + title + '}}',
    ] + nobreak(lines)) + '\n'


# notations : sans numéro, sans mention du document 1
notes = [l for l in d1[c1 + 1:e1]
         if not l.startswith((r'\printeditnotes', r'\tableofcontents', r'\renewcommand{\contentsname}'))
         and l.strip() != r'\clearpage']
notes = '\n'.join(notes)
notes = notes.replace(r'\section{Notations}', r'\section*{Notations}\addcontentsline{toc}{section}{Notations}', 1)
notes = re.sub(r'\\subsection\{([^}]*)\}',
               lambda m: r'\subsection*{' + m.group(1) + r'}\addcontentsline{toc}{subsection}{' + m.group(1) + '}',
               notes)
notes = r'\setcounter{section}{0}' + '\n' + r'\renewcommand{\theHsection}{d1.\arabic{section}}' + '\n' + notes + '\n'

p_title = '\n'.join(d0[b0 + 1:c0 + 1]) + '\n' + r'\tableofcontents' + '\n' + r'\clearpage' + '\n'
p0 = part('d0', 'Document 0 --- Cadre géométrique', d0[c0 + 1:bib0])
p4 = part('d4', 'Document 4 --- Le théorème asymptotique', d4[c4 + 1:bib4])
bib = '\n'.join(d0[bib0:ebib0]) + '\n' + '\n'.join(d4[bib4 + 1:ebib4]) + '\n' + r'\end{thebibliography}'

tex = (head + '\n' + r'\input{mfc_draft}' + '\n' + th4 + '\n' + r'\begin{document}' + '\n'
       + p_title + notes + p0 + p4 + bib + '\n\n' + r'\printeditnotes' + '\n' + r'\end{document}' + '\n')

os.makedirs(os.path.join(out, 'figures', 'questions'), exist_ok=True)
shutil.copy(os.path.join(D0, 'mfc_preamble.tex'), out)
shutil.copy(os.path.join(D4, 'mfc_draft.tex'), out)
for d in (D0, D4):
    for sub in ('figures', os.path.join('figures', 'questions')):
        p = os.path.join(d, sub)
        for f in os.listdir(p):
            if f.endswith('.pdf'):
                shutil.copy(os.path.join(p, f), os.path.join(out, sub))
open(os.path.join(out, 'mfc_final_cut_relecture_fr.tex'), 'w', encoding='utf-8').write(tex)
print('ok :', os.path.join(out, 'mfc_final_cut_relecture_fr.tex'))
