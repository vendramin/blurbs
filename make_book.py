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

Usage (from the repository root, after the notes are built):
    make book
    make book TITLE="Short notes on algebra"
or
    python3 make_book.py [-t TITLE]
    latexmk -pdf -outdir=book book/blurbs.tex

Options:
    -t, --title TITLE   Title of the collection (default: Blurbs).
                        It may contain LaTeX, e.g. -t 'Notes on \\(p\\)-groups'.
"""
import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(ROOT, "book")
ROW = re.compile(r"^\|\s*\[([\w-]+)\.pdf\]\([^)]*\)\s*\|\s*(.+?)\s*\|\s*$")

PREAMBLE = r"""\documentclass[12pt]{amsproc}
\usepackage{mynotes}
\usepackage{pdfpages}

\pdfstringdefDisableCommands{\def\({}\def\){}\def\blurbnumber#1{#1. }}
\hypersetup{linktoc=all,bookmarksnumbered,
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
% \blurb{number}{title}{file}: contents entry + bookmark on the first page.
\newcommand\blurb[3]{%
  \includepdf[pages=1,picturecommand={\globalpagenumber},
    pagecommand={\thispagestyle{empty}\phantomsection
      \addcontentsline{toc}{blurb}{\protect\blurbnumber{#1}#2}\label{note:#3}}]{#3.pdf}%
  \pdfximage{#3.pdf}%
  \ifnum\pdflastximagepages>1
    \includepdf[pages=2-,picturecommand={\globalpagenumber},
      pagecommand={\thispagestyle{empty}}]{#3.pdf}%
  \fi}
% Contents heading in the same green as the section titles of the notes.
\renewcommand\contentsnamefont{\color{green!30!black}\normalfont\bfseries}
\renewcommand\tableofcontents{%
  \pdfbookmark[1]{\contentsname}{contents}%
  \@starttoc{toc}\contentsname}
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


def main():
    parser = argparse.ArgumentParser(
        description="Collect all blurbs into a single PDF (book/blurbs.tex).")
    parser.add_argument("-t", "--title", default="Blurbs",
                        help="title of the collection (default: %(default)s)")
    args = parser.parse_args()

    entries = []
    with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as f:
        for line in f:
            m = ROW.match(line)
            if m:
                entries.append((m.group(1), m.group(2)))
    if not entries:
        sys.exit("No notes found in the README table.")

    missing = [n for n, _ in entries if not os.path.exists(os.path.join(ROOT, n + ".pdf"))]
    if missing:
        sys.exit("Missing PDFs (run make first): " + ", ".join(missing))

    listed = {n for n, _ in entries} | {"template"}
    unlisted = []
    for f in sorted(os.listdir(ROOT)):
        if f.endswith(".tex") and f[:-4] not in listed:
            with open(os.path.join(ROOT, f), encoding="utf-8", errors="ignore") as fh:
                if re.search(r"^\s*\\documentclass", fh.read(), re.M):
                    unlisted.append(f[:-4])
    if unlisted:
        print("Note: not in the README table, so left out:", ", ".join(unlisted))

    body = []
    for i, (name, title) in enumerate(entries, 1):
        tex = re.sub(r"\$([^$]*)\$", r"\\(\1\\)", title)
        body.append(f"\\blurb{{{i}}}{{{tex}}}{{{name}}}")

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "blurbs.tex"), "w", encoding="utf-8") as f:
        f.write(PREAMBLE.replace("@TITLE@", args.title) + "\n".join(body) + "\n\\end{document}\n")
    print(f"Wrote book/blurbs.tex with {len(entries)} notes.")


if __name__ == "__main__":
    main()
