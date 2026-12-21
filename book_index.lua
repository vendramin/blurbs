-- book_index.lua: the index of the book (run with texlua).
--
-- Each note writes its \index entries to NAME.idx, with its own page
-- numbers. This script collects the entries of every note in
-- book/blurbs.tex into book/notes.idx, with the page numbers of the
-- book: a note that starts on page 137 of the book adds 136 to each of
-- its page numbers. makeindex then turns book/notes.idx into
-- book/notes.ind, which the book prints at the end. If no note has
-- entries, book/notes.idx is left empty.
--
-- Usage, from the repository root, after make_book.py (make book does
-- this, followed by makeindex):
--     texlua book_index.lua

local TEX = "book/blurbs.tex"
local OUT = "book/notes.idx"

local function readfile(path)
  local f = io.open(path, "r")
  if not f then return nil end
  local s = f:read("a")
  f:close()
  return s
end

local tex = readfile(TEX)
if not tex then
  io.stderr:write("book_index.lua: no " .. TEX .. "; run make_book.py first.\n")
  os.exit(1)
end

local out = assert(io.open(OUT, "w"))
local page, entries, notes = 1, 0, 0     -- the first note starts on page 1
for line in tex:gmatch("[^\n]+") do
  local name = line:match("^\\blurb{%d+}{.*}{([%w_%-]+)}%s*$")
  if name then
    local doc = pdfe.open(name .. ".pdf")
    if not doc then
      io.stderr:write("book_index.lua: cannot read " .. name .. ".pdf\n")
      os.exit(1)
    end
    local npages = pdfe.getnofpages(doc)
    pdfe.close(doc)
    -- Every note writes NAME.idx, even without entries; a missing one
    -- means the note was not compiled with the current mynotes.sty, or
    -- the file was deleted. Its entries would be lost, so stop.
    local idx = readfile(name .. ".idx")
    if not idx then
      io.stderr:write("book_index.lua: no " .. name .. ".idx; compile "
        .. name .. ".tex again (latexmk -g " .. name .. ".tex).\n")
      os.exit(1)
    end
    if idx:find("\\indexentry") then notes = notes + 1 end
    for entry in idx:gmatch("[^\n]+") do
      local head, p = entry:match("^(\\indexentry.*}{)(%d+)}%s*$")
      if head then
        out:write(head, tonumber(p) + page - 1, "}\n")
        entries = entries + 1
      end
    end
    page = page + npages
  end
end
out:close()
print(string.format("book_index.lua: %d index entries from %d notes.", entries, notes))
