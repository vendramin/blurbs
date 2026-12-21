# make                 Build all notes
# make hilbert         Build hilbert.pdf (make hilbert.pdf works too)
# make template        Build template.pdf (make and make book skip it)
# make SOLUTIONS=1     Also build NAME-solutions.pdf for each note with solutions
# make wall SOLUTIONS=1  Same, for one note (make wall-solutions.pdf works too)
# make clean           Remove temporary files, keeping the PDFs
# make book            Build book/blurbs.pdf: all notes in one PDF with contents,
#                      the list of notes by subject (from TAGS) and an index
# make book TITLE="..." Same, with another title (default: Blurbs)
# make book INDEX=0    Same, without the index
# make book BYSUBJECT=0  Same, without the list of notes by subject
# make book EXCLUDE="convex mckay"     Same, without these notes
# make book SUBJECT="math.GR math.RA"  Same, only the notes of these subjects
# make distclean       Also remove the PDFs of the notes

# Skip shared inputs (e.g. mystuff.tex) and filenames containing spaces.
SOURCES := $(shell grep -ls '^[[:space:]]*\\documentclass' *.tex | grep -v '[[:space:]]')
NOTES   := $(SOURCES:.tex=)
PDFS    := $(SOURCES:.tex=.pdf)

# Files that make and make book skip; make <name> still builds them.
SKIP    := template
BUILD   := $(filter-out $(SKIP:=.pdf),$(PDFS))

# Notes with solutions: \begin{sol} at the start of a line (commented-out
# solutions do not count). NAME-solutions.pdf is the whole note with its
# solutions; the usual NAME.pdf leaves them out.
SOLSUFFIX := -solutions
SOLNOTES  := $(shell grep -ls '^[[:space:]]*\\begin{sol}' $(SOURCES))
SOLPDFS   := $(SOLNOTES:.tex=$(SOLSUFFIX).pdf)
WANTSOLS  := $(filter-out 0 no,$(SOLUTIONS))

# Let latexmk track changes to the notes, style files and bibliography.
.PHONY: all book clean distclean $(NOTES) $(PDFS) $(SOLPDFS)
all: $(BUILD) $(if $(WANTSOLS),$(SOLPDFS))

ifneq ($(SOURCES),)
$(NOTES): %: %.pdf

# A note without NAME.idx (its index entries, which make book needs) is
# compiled again even if latexmk thinks NAME.pdf is up to date.
$(PDFS): %.pdf: %.tex
	latexmk -pdf -synctex=1 -interaction=nonstopmode -halt-on-error -file-line-error \
	  $$([ -f "$*.idx" ] || echo -g) "$<"

# The edition with solutions: same source, its own job name (so its .aux
# does not replace the one other notes read), with the [solutions] option.
$(SOLPDFS): %$(SOLSUFFIX).pdf: %.pdf
	latexmk -pdf -synctex=1 -interaction=nonstopmode -halt-on-error -file-line-error \
	  -jobname="$*$(SOLSUFFIX)" -usepretex='\PassOptionsToPackage{solutions}{mynotes}' "$*.tex"
ifneq ($(WANTSOLS),)
$(foreach n,$(SOLNOTES:.tex=),$(eval $(n): $(n)$(SOLSUFFIX).pdf))
endif

# For \externaldocument[prefix:]{name}[url], build name.pdf first.
# This lets latexmk create name.aux before the referring note is compiled.
xrdeps = $(shell sed -nE 's/^[[:space:]]*\\externaldocument[^{}%]*\{([^}]+)\}.*/\1.pdf/p' "$(1)")
$(foreach src,$(SOURCES),$(eval $(src:.tex=.pdf): $(call xrdeps,$(src))))

# All notes in one PDF (book/blurbs.pdf), in the order of the README table.
# Only the notes that go into the book are built (EXCLUDE and SUBJECT leave
# the others alone), plus the notes they cite with \externaldocument.
BOOKNOTES = $(if $(EXCLUDE),-x "$(EXCLUDE)") $(if $(SUBJECT),-s "$(SUBJECT)")
book:
	@set -e; pdfs=$$(python3 make_book.py --list $(BOOKNOTES)); \
	  $(MAKE) --no-print-directory $$pdfs
	python3 make_book.py $(if $(TITLE),-t "$(TITLE)") $(if $(filter 0 no,$(BYSUBJECT)),--no-by-subject) \
	  $(if $(filter 0 no,$(INDEX)),--no-index) $(BOOKNOTES)
	texlua book_links.lua
	texlua book_index.lua
	if [ -s book/notes.idx ]; then makeindex -q book/notes.idx; else rm -f book/notes.ind; fi
	latexmk -pdf -outdir=book -interaction=nonstopmode -halt-on-error book/blurbs.tex

clean:
	latexmk -c -bibtex-cond1 $(foreach src,$(SOURCES),"$(src)")
	$(foreach n,$(SOLNOTES:.tex=),latexmk -c -bibtex-cond1 -jobname="$(n)$(SOLSUFFIX)" "$(n).tex";)
	-[ -f book/blurbs.tex ] && latexmk -c -outdir=book book/blurbs.tex

distclean: clean
	$(RM) $(foreach pdf,$(PDFS) $(SOLPDFS),"./$(pdf)")
	$(RM) -r book
endif
