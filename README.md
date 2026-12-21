# Blurbs

Short notes on topics in algebra I have enjoyed learning about.
Browse them [here](https://leandrovendramin.org/blurbs.html).

## Contents

| File  | Topic |
|-------|-------|
| [akizuki.pdf](https://github.com/vendramin/blurbs/blob/main/akizuki.pdf) | Akizuki's theorem on commutative artinian rings |
| [andrunakievic_rjabuhin.pdf](https://github.com/vendramin/blurbs/blob/main/andrunakievic_rjabuhin.pdf) | The Andrunakievič–Rjabuhin theorem on reduced rings |
| [baumslag_wiegold.pdf](https://github.com/vendramin/blurbs/blob/main/baumslag_wiegold.pdf) | The Baumslag–Wiegold theorem on finite nilpotent groups |
| [berkovich.pdf](https://github.com/vendramin/blurbs/blob/main/berkovich.pdf) | Berkovich's theorem on subgroups of minimal index |
| [biorderable.pdf](https://github.com/vendramin/blurbs/blob/main/biorderable.pdf) | Bi-orderable groups |
| [burnside.pdf](https://github.com/vendramin/blurbs/blob/main/burnside.pdf) | Burnside's normal $p$-complement theorem |
| [chermak_delgado.pdf](https://github.com/vendramin/blurbs/blob/main/chermak_delgado.pdf) | The Chermak–Delgado subgroup |
| [conjugacy.pdf](https://github.com/vendramin/blurbs/blob/main/conjugacy.pdf) | Bounds for the number of conjugacy classes |
| [convex.pdf](https://github.com/vendramin/blurbs/blob/main/convex.pdf) | Convex sets and sum of squares |
| [cyclic.pdf](https://github.com/vendramin/blurbs/blob/main/cyclic.pdf) | Burnside's theorem on cyclic numbers |
| [dedekind.pdf](https://github.com/vendramin/blurbs/blob/main/dedekind.pdf) | Dedekind-finite rings |
| [diffuse.pdf](https://github.com/vendramin/blurbs/blob/main/diffuse.pdf) | Diffuse groups |
| [fitting.pdf](https://github.com/vendramin/blurbs/blob/main/fitting.pdf) | The Fitting subgroup and Baer's theorem |
| [fourier.pdf](https://github.com/vendramin/blurbs/blob/main/fourier.pdf) | Fourier analysis on finite groups |
| [frobenius.pdf](https://github.com/vendramin/blurbs/blob/main/frobenius.pdf) | Frobenius' theorem on real division algebras |
| [gardam.pdf](https://github.com/vendramin/blurbs/blob/main/gardam.pdf) | Gardam's theorem on units |
| [hall.pdf](https://github.com/vendramin/blurbs/blob/main/hall.pdf) | Hall's theorems on solvable groups |
| [hilbert.pdf](https://github.com/vendramin/blurbs/blob/main/hilbert.pdf) | Hilbert's weak Nullstellensatz |
| [horosevskii.pdf](https://github.com/vendramin/blurbs/blob/main/horosevskii.pdf) | Orders of automorphisms of finite groups |
| [hurwitz.pdf](https://github.com/vendramin/blurbs/blob/main/hurwitz.pdf) | Hurwitz's theorem on sum of squares |
| [isaacs.pdf](https://github.com/vendramin/blurbs/blob/main/isaacs.pdf) | Isaacs' theorem on orbits of automorphism groups |
| [ito.pdf](https://github.com/vendramin/blurbs/blob/main/ito.pdf) | Ito's factorization theorem |
| [jacobson.pdf](https://github.com/vendramin/blurbs/blob/main/jacobson.pdf) | Jacobson's commutativity theorem |
| [kolchin.pdf](https://github.com/vendramin/blurbs/blob/main/kolchin.pdf) | Kolchin's theorem on groups of unipotent matrices |
| [lagrange.pdf](https://github.com/vendramin/blurbs/blob/main/lagrange.pdf) | Lagrange's four-square theorem |
| [landau.pdf](https://github.com/vendramin/blurbs/blob/main/landau.pdf) | Landau's theorem on conjugacy classes |
| [left.pdf](https://github.com/vendramin/blurbs/blob/main/left.pdf) | Left-orderable groups |
| [mckay.pdf](https://github.com/vendramin/blurbs/blob/main/mckay.pdf) | From Cauchy's theorem to quadratic reciprocity |
| [modules.pdf](https://github.com/vendramin/blurbs/blob/main/modules.pdf) | Modules over a matrix algebra |
| [nilpotent.pdf](https://github.com/vendramin/blurbs/blob/main/nilpotent.pdf) | Wedderburn's theorem on nilpotent algebras |
| [passman.pdf](https://github.com/vendramin/blurbs/blob/main/passman.pdf) | Passman's and Connell's theorems on group algebras | 
| [rickart.pdf](https://github.com/vendramin/blurbs/blob/main/rickart.pdf) | Rickart's theorem: analytic proof |
| [scorza.pdf](https://github.com/vendramin/blurbs/blob/main/scorza.pdf) | Scorza's theorem on coset representatives and Hall's marriage theorem |
| [schur.pdf](https://github.com/vendramin/blurbs/blob/main/schur.pdf) | Gustafson's theorem and Schur's theorem |
| [schur_zassenhaus.pdf](https://github.com/vendramin/blurbs/blob/main/schur_zassenhaus.pdf) | The Schur–Zassenhaus theorem on complements |
| [skolem_noether.pdf](https://github.com/vendramin/blurbs/blob/main/skolem_noether.pdf) | The Skolem–Noether theorem |
| [transfer.pdf](https://github.com/vendramin/blurbs/blob/main/transfer.pdf) | The transfer map and Schur's commutator theorem |
| [up.pdf](https://github.com/vendramin/blurbs/blob/main/up.pdf) | Groups with the unique product property |
| [wall.pdf](https://github.com/vendramin/blurbs/blob/main/wall.pdf) | Wall's theorem on maximal subgroups |
| [wedderburn.pdf](https://github.com/vendramin/blurbs/blob/main/wedderburn.pdf) | A short proof of Wedderburn's theorem |
| [zipper.pdf](https://github.com/vendramin/blurbs/blob/main/zipper.pdf) | Subnormality and Wielandt's zipper theorem |

## The collection

`make book` collects the notes into `book/blurbs.pdf`, with a table of
contents and, at the end, the notes by subject and an index. 

#### Options:

```
make book TITLE="Short notes on algebra"   # another title (default: Blurbs)
make book INDEX=0                          # leave out the index
make book BYSUBJECT=0                      # leave out the notes by subject
make book EXCLUDE="convex mckay"           # leave out these notes
make book SUBJECT="math.GR math.RA"        # only the notes of these subjects
```
Options can be combined, e.g. `make book SUBJECT=math.GR EXCLUDE=convex INDEX=0
TITLE="Blurbs on groups"`. `SUBJECT` takes subjects of `TAGS` (see below; `GR` is
short for `math.GR`), and a note in any of them goes into the book; by default
the book has all notes. `EXCLUDE` always wins: an excluded note is left out
whatever its subjects. Names in both can be separated by spaces or commas. The
notes left are numbered 1,2,3,... in the order of the table. `make book` only
compiles the notes that go into the book, plus the notes they cite with
`\externaldocument` (it needs their labels).

#### Index

The index of the book collects the `\index{...}` entries of all the notes, with
the page numbers of the book. A note prints no index of its own. The book needs
`texlua` and `makeindex`, which come with TeX Live.

#### Notes by subject

The book ends with the notes grouped by subject, taken from the file `TAGS`
(without a `TAGS` file, this part is left out). 
```
math.GR:
burnside
hall

math.RA:
wedderburn
```
Subjects are [arXiv math classes](https://arxiv.org/archive/math) 
and appear with their arXiv names, e.g. "Group
Theory (math.GR)". 
For a subject of your own, give its name after the colon, e.g. `orderable:
Orderable groups`.
Subjects appear in the order of TAGS; subjects without notes
are left out. 
The list only has the notes in the book, under all their subjects, so in a
book made with `SUBJECT=math.GR` a note cross-listed in math.RA also appears
under Rings and Algebras. 

## License

The notes (`.tex` and `.pdf` files) are licensed under a
[Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/).
The style file is under the MIT License.

Comments and corrections are welcome: open an issue or email
Leandro.Vendramin@vub.be.
