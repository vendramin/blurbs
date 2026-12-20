# make                 Build all notes
# make hilbert         Build hilbert.pdf (make hilbert.pdf works too)
# make template        Build template.pdf (make and make book skip it)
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

# Let latexmk track changes to the notes, style files and bibliography.
.PHONY: all book clean distclean $(NOTES) $(PDFS)
all: $(BUILD)

ifneq ($(SOURCES),)
$(NOTES): %: %.pdf

$(PDFS): %.pdf: %.tex
	latexmk -pdf -synctex=1 -interaction=nonstopmode -halt-on-error -file-line-error "$<"

# For \externaldocument[prefix:]{name}[url], build name.pdf first.
# This lets latexmk create name.aux before the referring note is compiled.
xrdeps = $(shell sed -nE 's/^[[:space:]]*\\externaldocument[^{}%]*\{([^}]+)\}.*/\1.pdf/p' "$(1)")
$(foreach src,$(SOURCES),$(eval $(src:.tex=.pdf): $(call xrdeps,$(src))))

# All notes in one PDF (book/blurbs.pdf), in the order of the README table.
book: $(BUILD)
	python3 make_book.py $(if $(TITLE),-t "$(TITLE)") $(if $(filter-out 0 no,$(INDEX)),-i) \
	  $(if $(EXCLUDE),-x "$(EXCLUDE)") $(if $(SUBJECT),-s "$(SUBJECT)")
	latexmk -pdf -outdir=book -interaction=nonstopmode -halt-on-error book/blurbs.tex

clean:
	latexmk -c -bibtex-cond1 $(foreach src,$(SOURCES),"$(src)")
	-[ -f book/blurbs.tex ] && latexmk -c -outdir=book book/blurbs.tex

distclean: clean
	$(RM) $(foreach pdf,$(PDFS),"./$(pdf)")
	$(RM) -r book
endif
