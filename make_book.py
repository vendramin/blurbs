#!/usr/bin/env python3
"""Collect all blurbs into a single PDF.

Reads the table in README.md (order and titles) and writes book/blurbs.tex.
That file uses the same class and style as the notes (amsproc + mynotes)
for the front page and the contents, and glues the compiled notes
together with pdfpages. Contents entries, page numbers and PDF bookmarks
are links to the notes.

Page numbers work as in a volume of collected papers: every note keeps its
own page numbers untouched, and the collection adds a running page number
of its own, in the top right corner of the paper, above and to the right
of the notes' headers. The running numbers start at 1 on the first page of
the first note; the title page and the contents are numbered i, ii, ...
The same numbers are used in the contents and as PDF page labels.

Links: pdfpages copies the pages of the notes but not their links.
book_links.lua (run with texlua, which comes with TeX) reads them from the
notes' PDFs into book/links.tex, and this file puts them back on each page:
links inside a note, links between notes (as jumps inside the book) and web
links all work in the book. make book runs it before LaTeX.

Index (on by default; --no-index leaves it out): the \\index entries of all
notes, with the page numbers of the book, at the very end. Each note writes
its entries to NAME.idx (mynotes.sty has \\makeindex); book_index.lua
collects them into book/notes.idx with the page numbers shifted, makeindex
sorts them into book/notes.ind, and this file prints that. make book runs
both steps before LaTeX. Notes without entries simply do not appear.

Notes by subject (on by default; --no-by-subject leaves it out): after the
notes, the notes grouped by subject, as listed in the file TAGS. Without a
TAGS file the book simply has no list by subject. Each subject starts with a
line "code:", followed by the names of its notes, one per line, without
extension. A note may appear under several subjects. Blank lines and lines
starting with # are ignored. Example:

    math.GR:
    burnside
    hall

    math.RA:
    wedderburn

Codes of arXiv math classes (math.GR, math.RA, ...) are shown with their
arXiv names, e.g. "Group Theory (math.GR)". For a subject of your own, give
its name after the colon, e.g. "orderable: Orderable groups"; this also
overrides the arXiv name. Subjects appear in the order of TAGS, and the
notes of a subject in the order of the book. Subjects without notes are
left out.

Choosing the notes: by default the book has every note of the README table.
With -s, only the notes of the given subjects of TAGS (a note in any of
them is included); with -x, the given notes are left out, whatever the
subjects. The notes left are numbered 1, 2, 3, ... in the order of the
table, and the list of notes by subject only lists them (under all their subjects
in TAGS, so cross-listed notes still show up under their other subjects).

Usage (from the repository root, after the notes are built):
    make book
    make book TITLE="Short notes on algebra"
    make book INDEX=0
    make book BYSUBJECT=0
    make book EXCLUDE="convex mckay"
    make book SUBJECT="math.GR math.RA"
or
    python3 make_book.py [-t TITLE] [--no-by-subject] [--no-index] [-x NOTES] [-s SUBJECTS]
    texlua book_links.lua
    texlua book_index.lua && makeindex -q book/notes.idx
    latexmk -pdf -outdir=book book/blurbs.tex

Options:
    -t, --title TITLE     Title of the collection (default: Blurbs).
                          It may contain LaTeX, e.g. -t 'Notes on \\(p\\)-groups'.
    --no-by-subject       Leave out the list of notes by subject (by default
                          the book has one, if there is a TAGS file).
    --no-index            Leave out the index (by default the book has one).
    -x, --exclude NOTES   Leave out these notes (names separated by spaces
                          or commas, without extension).
    -s, --subject CODES   Only the notes of these subjects of TAGS (codes
                          separated by spaces or commas; GR is short for
                          math.GR). Default: all notes.
"""
import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(ROOT, "book")
TAGS_FILE = os.path.join(ROOT, "TAGS")
ROW = re.compile(r"^\|\s*\[([\w-]+)\.pdf\]\([^)]*\)\s*\|\s*(.+?)\s*\|\s*$")
SUBJECT = re.compile(r"^(\S+?)\s*:\s*(.*)$")

# arXiv subject classes in mathematics: https://arxiv.org/archive/math
ARXIV_MATH = {
    "math.AC": "Commutative Algebra",
    "math.AG": "Algebraic Geometry",
    "math.AP": "Analysis of PDEs",
    "math.AT": "Algebraic Topology",
    "math.CA": "Classical Analysis and ODEs",
    "math.CO": "Combinatorics",
    "math.CT": "Category Theory",
    "math.CV": "Complex Variables",
    "math.DG": "Differential Geometry",
    "math.DS": "Dynamical Systems",
    "math.FA": "Functional Analysis",
    "math.GM": "General Mathematics",
    "math.GN": "General Topology",
    "math.GR": "Group Theory",
    "math.GT": "Geometric Topology",
    "math.HO": "History and Overview",
    "math.IT": "Information Theory",
    "math.KT": "K-Theory and Homology",
    "math.LO": "Logic",
    "math.MG": "Metric Geometry",
    "math.MP": "Mathematical Physics",
    "math.NA": "Numerical Analysis",
    "math.NT": "Number Theory",
    "math.OA": "Operator Algebras",
    "math.OC": "Optimization and Control",
    "math.PR": "Probability",
    "math.QA": "Quantum Algebra",
    "math.RA": "Rings and Algebras",
    "math.RT": "Representation Theory",
    "math.SG": "Symplectic Geometry",
    "math.SP": "Spectral Theory",
    "math.ST": "Statistics Theory",
}

PREAMBLE = r"""\documentclass[12pt]{amsproc}
\usepackage{mynotes}
\usepackage{pdfpages}

\pdfstringdefDisableCommands{\def\({}\def\){}\def\blurbnumber#1{#1. }%
  \def\blurbnonumber{}}
\hypersetup{linktoc=all,bookmarksnumbered,bookmarksdepth=2,
  pdftitle={@TITLE@},pdfauthor={Leandro Vendramin}}

% One contents line per note: number, title, dotted leader, page.
\makeatletter
\providecommand*\@pnumwidth{1.6em}
\providecommand*\@tocrmarg{2.55em}
\providecommand*\@dotsep{4.5}
\newcommand*\toclevel@blurb{1}
% Small type for the entries, smaller still for the page numbers.
\newcommand*\l@blurb[2]{\par%
  {\small\noindent\hangindent2em\rightskip\@tocrmarg\parfillskip-\rightskip
   #1\nobreak
   \leaders\hbox{$\m@th\mkern\@dotsep mu\hbox{.}\mkern\@dotsep mu$}\hfill
   \nobreak\hb@xt@\@pnumwidth{\hfil\footnotesize#2}\par}}
\newcommand*\blurbnumber[1]{\hb@xt@2em{#1.\hfil}}
% Same indentation, no number (for the index line in the contents).
\newcommand*\blurbnonumber{\hb@xt@2em{\hfil}}
% Pages of the notes, as in collected papers: each note keeps its own page
% numbers, and the running page number of the collection goes in the top
% right corner of the paper, above and to the right of the notes'
% headers, where the notes print nothing. The note's page is placed
% unchanged; nothing of it is covered. With mynotes the header's text
% starts about .76in below the top edge and ends 1in from the right edge.
% Move the number with \globalpagenumbertop (top edge of the paper to the
% baseline of the number) and \globalpagenumberright (right edge of the
% paper to the right end of the number).
\newlength\globalpagenumbertop
\setlength\globalpagenumbertop{0.45in}
\newlength\globalpagenumberright
\setlength\globalpagenumberright{0.4in}
\newcommand*\globalpagenumber{%
  \put(0,0){\hbox to\paperwidth{\hfil
    \raisebox{\dimexpr\paperheight-\globalpagenumbertop\relax}%
      {\mynotes@small\color{mnMuted}\thepage}%
    \hskip\globalpagenumberright}}}
% Links of the notes: book_links.lua reads them from the notes' PDFs and
% writes book/links.tex, one macro per page; \booklinks calls the one for
% the current page. Without book/links.tex the book is built without them.
\newcommand*\booklinks{%
  \setlength{\unitlength}{1bp}%
  \csname booklinks@\number\value{page}\endcsname}
\InputIfFileExists{book/links.tex}{}{}
% \blurb{number}{title}{file}: contents entry + bookmark on the first page.
\newcommand\blurb[3]{%
  \includepdf[pages=1,picturecommand={\globalpagenumber\booklinks},
    pagecommand={\thispagestyle{empty}\phantomsection
      \addcontentsline{toc}{blurb}{\protect\blurbnumber{#1}#2}\label{note:#3}}]{#3.pdf}%
  \pdfximage{#3.pdf}%
  \ifnum\pdflastximagepages>1
    \includepdf[pages=2-,picturecommand={\globalpagenumber\booklinks},
      pagecommand={\thispagestyle{empty}}]{#3.pdf}%
  \fi}
% Contents heading in the same teal as the section titles of the notes.
\renewcommand\contentsnamefont{\color{mnTeal}\normalfont\bfseries}
\renewcommand\tableofcontents{%
  \pdfbookmark[1]{\contentsname}{contents}%
  \@starttoc{toc}\contentsname}
% Notes by subject: a heading like the contents heading, one block per
% subject, and contents-like lines that link to the notes.
\newcommand\subjectindexname{Notes by subject}
\newenvironment{subjectindex}{%
  \clearpage\phantomsection
  \addtocontents{toc}{\protect\addvspace{.5\linespacing}}%
  \addcontentsline{toc}{blurb}{\protect\blurbnonumber\subjectindexname}%
  \par\removelastskip\vskip\z@skip
  \@startsection{}\@M\z@{\linespacing\@plus\linespacing}%
    {.5\linespacing}{\centering\contentsnamefont}{\subjectindexname}}{}
% \blurbsubject{name}{code}: heading of a subject, with a bookmark.
\newcommand\blurbsubject[2]{%
  \par\addvspace{.9\linespacing\@plus.3\linespacing}%
  \pdfbookmark[2]{#1 (#2)}{subject:#2}%
  {\noindent\normalfont\bfseries\color{mnTeal}#1%
   \enspace{\mdseries\small\color{mnMuted}(#2)}\par}%
  \nobreak\vskip.3\linespacing}
% \subjectentry{number}{title}{file}: a line of the list.
\newcommand\subjectentry[3]{%
  \l@blurb{\hyperref[note:#3]{\blurbnumber{#1}#2}}{\pageref{note:#3}}%
  \penalty100 }
% The index of the book: book/notes.ind, made from the \index entries of the
% notes by book_index.lua and makeindex. Two columns, with a line in the
% contents and a bookmark; nothing if there is no book/notes.ind.
\renewcommand\@indextitlestyle{\twocolumn[\phantomsection
  \addtocontents{toc}{\protect\addvspace{.5\linespacing}}%
  \addcontentsline{toc}{blurb}{\protect\blurbnonumber\indexname}%
  \@startsection{}\@M\z@{\linespacing\@plus\linespacing}%
    {.5\linespacing}{\centering\contentsnamefont}{\indexname}]}
\newcommand\bookindex{\IfFileExists{book/notes.ind}{\input{book/notes.ind}}{}}
\makeatother

\renewcommand{\course}{@TITLE@}
\title{@TITLE@}
\author{Leandro Vendramin -- Vrije Universiteit Brussel}
\begin{document}

% Front matter (title page and contents) is numbered i, ii, ...; no
% "/ total" in its footer, since the total counts the whole collection.
\renewcommand\PreviousTotalPages{0}
\pagenumbering{roman}
\maketitle

\vspace*{-1.5\linespacing}
\tableofcontents

% The running page numbers start at 1 on the first page of the first note,
% on a right-hand page if the document is two-sided.
\cleardoublepage
\pagenumbering{arabic}
"""


def to_latex(title):
    """README titles use $...$ for maths; write it as \\(...\\)."""
    return re.sub(r"\$([^$]*)\$", r"\\(\1\\)", title)


def read_tags(path, notes, quiet=False):
    """Read TAGS: a list of (code, name, [notes]) in the order of the file.

    Stops with an error for a malformed line or an unknown code without a
    name; warns about notes that are not in the README table.
    """
    if not os.path.exists(path):
        sys.exit("No TAGS file: the list by subject and the choice of subjects need one (see make_book.py).")
    subjects = {}  # code -> [name, [notes]], in the order of the file
    current = None  # code of the subject being read; "" after a bad code
    errors, unknown = [], []
    with open(path, encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            m = SUBJECT.match(line)
            if m:
                code, name = m.group(1), m.group(2).strip()
                if not name and code not in ARXIV_MATH:
                    errors.append(f"TAGS line {lineno}: unknown arXiv class '{code}' "
                                  f"(for a subject of your own write '{code}: Name')")
                    current = ""
                    continue
                if code not in subjects:
                    subjects[code] = [name or ARXIV_MATH[code], []]
                elif name:
                    subjects[code][0] = name
                current = code
                continue
            if current is None:
                errors.append(f"TAGS line {lineno}: '{line}' comes before any subject")
                current = ""  # report this once, not for every following line
                continue
            if current == "":
                continue
            note = re.sub(r"\.(tex|pdf)$", "", line)
            if note not in notes:
                unknown.append(f"{note} (TAGS line {lineno})")
            elif note not in subjects[current][1]:
                subjects[current][1].append(note)
    if errors:
        sys.exit("\n".join(errors))
    if unknown and not quiet:
        print("Note: in TAGS but not in the README table, so left out of the list by subject:",
              ", ".join(unknown))
    return [(code, name, ns) for code, (name, ns) in subjects.items()]


def index_body(subjects, entries):
    """LaTeX for the list of notes by subject, for the notes in the book; empty if
    no subject has any of them."""
    number = {name: i for i, (name, _) in enumerate(entries, 1)}
    title = dict(entries)
    out = []
    for code, name, notes in subjects:
        notes = sorted((n for n in notes if n in number), key=number.get)
        if not notes:
            continue
        out.append(f"\\blurbsubject{{{name}}}{{{code}}}")
        for note in notes:
            out.append(f"\\subjectentry{{{number[note]}}}{{{to_latex(title[note])}}}{{{note}}}")
    if not out:
        return []
    return ["", "\\begin{subjectindex}"] + out + ["\\end{subjectindex}"]


def split_names(values):
    """Names given as -x/-s values, separated by spaces or commas."""
    return [v for value in values for v in re.split(r"[\s,]+", value) if v]


def main():
    parser = argparse.ArgumentParser(
        description="Collect all blurbs into a single PDF (book/blurbs.tex).")
    parser.add_argument("-t", "--title", default="Blurbs",
                        help="title of the collection (default: %(default)s)")
    parser.add_argument("--no-by-subject", action="store_true",
                        help="leave out the list of notes by subject (by default "
                             "the book has one, if there is a TAGS file)")
    parser.add_argument("--no-index", action="store_true",
                        help="leave out the index (by default the book has one)")
    parser.add_argument("-x", "--exclude", action="append", default=[], metavar="NOTES",
                        help="leave out these notes (separated by spaces or commas)")
    parser.add_argument("-s", "--subject", action="append", default=[], metavar="CODES",
                        help="only the notes of these subjects of TAGS "
                             "(separated by spaces or commas; default: all notes)")
    parser.add_argument("--list", action="store_true",
                        help="only print the PDFs the book needs (make book builds "
                             "just these) and write nothing")
    args = parser.parse_args()
    # With --list, the notes below are printed by the real run, not twice.
    note = (lambda *a: None) if args.list else print

    entries = []
    with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as f:
        for line in f:
            m = ROW.match(line)
            if m:
                entries.append((m.group(1), m.group(2)))
    if not entries:
        sys.exit("No notes found in the README table.")
    table = {n for n, _ in entries}

    listed = table | {"template"}
    unlisted = []
    for f in sorted(os.listdir(ROOT)):
        if f.endswith(".tex") and f[:-4] not in listed:
            with open(os.path.join(ROOT, f), encoding="utf-8", errors="ignore") as fh:
                if re.search(r"^\s*\\documentclass", fh.read(), re.M):
                    unlisted.append(f[:-4])
    if unlisted:
        note("Note: not in the README table, so left out:", ", ".join(unlisted))

    # The list by subject is on by default, but needs TAGS; without it the
    # book simply has none. Choosing subjects (-s) does need TAGS.
    by_subject = not args.no_by_subject and bool(args.subject or os.path.exists(TAGS_FILE))
    if not args.no_by_subject and not by_subject:
        note("Note: no TAGS file, so no list of notes by subject.")
    subjects = read_tags(TAGS_FILE, table, args.list) if by_subject or args.subject else []

    # Only the notes of the chosen subjects (a note in any of them).
    chosen = []
    if args.subject:
        codes = [code for code, _, _ in subjects]
        bad = []
        for code in split_names(args.subject):
            if code not in codes and "math." + code in codes:
                code = "math." + code
            if code not in codes:
                bad.append(code)
            elif code not in chosen:
                chosen.append(code)
        if bad:
            sys.exit("Not a subject of TAGS: " + ", ".join(bad))
        keep = {n for code, _, notes in subjects if code in chosen for n in notes}
        entries = [e for e in entries if e[0] in keep]

    # Leave out the excluded notes, whatever the subjects.
    exclude = [re.sub(r"\.(tex|pdf)$", "", n) for n in split_names(args.exclude)]
    typos = [n for n in exclude if n not in table]
    if typos:
        note("Note: not in the README table, so nothing to exclude:", ", ".join(typos))
    entries = [e for e in entries if e[0] not in exclude]
    if not entries:
        sys.exit("No notes left for the book.")
    if args.list:
        print(" ".join(n + ".pdf" for n, _ in entries))
        return

    missing = [n for n, _ in entries if not os.path.exists(os.path.join(ROOT, n + ".pdf"))]
    if missing:
        sys.exit("Missing PDFs (run make first): " + ", ".join(missing))

    body = [f"\\blurb{{{i}}}{{{to_latex(title)}}}{{{name}}}"
            for i, (name, title) in enumerate(entries, 1)]

    index = []
    if by_subject:
        index = index_body(subjects, entries)
        if not index:
            print("Note: no subject in TAGS has notes in the book, so no list by subject.")
    body += index
    if not args.no_index:
        body += ["", "\\bookindex"]

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "blurbs.tex"), "w", encoding="utf-8") as f:
        f.write(PREAMBLE.replace("@TITLE@", args.title) + "\n".join(body) + "\n\\end{document}\n")
    n_subjects = sum(1 for line in index if line.startswith("\\blurbsubject{"))
    details = []
    if chosen:
        details.append("subjects " + ", ".join(chosen))
    excluded = [n for n in exclude if n in table]
    if excluded:
        details.append("excluded " + ", ".join(excluded))
    details = f" ({'; '.join(details)})" if details else ""
    extra = f", notes by subject ({n_subjects} subjects)" if n_subjects else ""
    extra += "" if args.no_index else ", index"
    print(f"Wrote book/blurbs.tex with {len(entries)} notes{details}{extra}.")


if __name__ == "__main__":
    main()
