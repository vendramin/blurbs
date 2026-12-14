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
	latexmk -pdf -interaction=nonstopmode -halt-on-error -file-line-error "$<"

clean:
	latexmk -c -bibtex-cond1 $(foreach src,$(SOURCES),"$(src)")
	$(RM) *.synctex.gz

distclean: clean
	$(RM) $(foreach pdf,$(PDFS),"./$(pdf)")
endif
