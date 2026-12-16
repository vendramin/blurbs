# make                 Build all notes
# make hilbert         Build hilbert.pdf (make hilbert.pdf works too)
# make clean           Remove temporary files, keeping the PDFs
# make distclean       Also remove the PDFs of the notes

# Skip shared inputs (e.g. mystuff.tex) and filenames containing spaces.
SOURCES := $(shell grep -ls '^[[:space:]]*\\documentclass' *.tex | grep -v '[[:space:]]')
NOTES   := $(SOURCES:.tex=)
PDFS    := $(SOURCES:.tex=.pdf)

# Let latexmk track changes to the notes, style files and bibliography.
.PHONY: all clean distclean $(NOTES) $(PDFS)
all: $(PDFS)

ifneq ($(SOURCES),)
$(NOTES): %: %.pdf

$(PDFS): %.pdf: %.tex
	latexmk -pdf -synctex=1 -interaction=nonstopmode -halt-on-error -file-line-error "$<"

# Cross-references between notes: if a note says
#   \useblurb{zipper}  (or \externaldocument[zipper:]{zipper})
# then it needs zipper.aux, so zipper.pdf must be built first.
xrdeps = $(patsubst %,%.pdf,$(shell sed -nE 's/^[^%]*\\(externaldocument(\[[^]]*\])?|useblurb)\{([^}]*)\}.*/\3/p' "$(1)"))
$(foreach src,$(SOURCES),$(eval $(src:.tex=.pdf): $(call xrdeps,$(src))))

clean:
	latexmk -c -bibtex-cond1 $(foreach src,$(SOURCES),"$(src)")

distclean: clean
	$(RM) $(foreach pdf,$(PDFS),"./$(pdf)")
endif
