# make                 Build all notes
# make hilbert         Build hilbert.pdf (make hilbert.pdf works too)
# make template        Build template.pdf (make and make book skip it)
# make SOLUTIONS=1     Also build NAME-solutions.pdf for each note with solutions
# make wall SOLUTIONS=1  Same, for one note (make wall-solutions.pdf works too)
# make clean           Remove temporary files, keeping the PDFs
# make book            Build book/blurbs.pdf: all notes in one PDF with contents
# make book TITLE="..." Same, with another title (default: Blurbs)
# make book INDEX=1    Same, with an index by subject at the end (from TAGS)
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

$(PDFS): %.pdf: %.tex
	latexmk -pdf -synctex=1 -interaction=nonstopmode -halt-on-error -file-line-error "$<"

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
book: $(BUILD)
	python3 make_book.py $(if $(TITLE),-t "$(TITLE)") $(if $(filter-out 0 no,$(INDEX)),-i) \
	  $(if $(EXCLUDE),-x "$(EXCLUDE)") $(if $(SUBJECT),-s "$(SUBJECT)")
	texlua book_links.lua
	latexmk -pdf -outdir=book -interaction=nonstopmode -halt-on-error book/blurbs.tex

clean:
	latexmk -c -bibtex-cond1 $(foreach src,$(SOURCES),"$(src)")
	$(foreach n,$(SOLNOTES:.tex=),latexmk -c -bibtex-cond1 -jobname="$(n)$(SOLSUFFIX)" "$(n).tex";)
	-[ -f book/blurbs.tex ] && latexmk -c -outdir=book book/blurbs.tex

distclean: clean
	$(RM) $(foreach pdf,$(PDFS) $(SOLPDFS),"./$(pdf)")
	$(RM) -r book
endif
