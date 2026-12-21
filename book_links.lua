-- book_links.lua: links of the notes for the book (run with texlua).
--
-- pdfpages copies the pages of the notes into the book, but not their
-- links. This script reads, with LuaTeX's own PDF reader (no extra
-- software), the links and destinations of every note in book/blurbs.tex
-- and writes book/links.tex. When the book is compiled, each page of a
-- note gets its links back, at the same place:
--
--   * links inside a note (references, citations) jump to the same place
--     in the book;
--   * links to another note of the collection (blurbs/blob/main/NAME.pdf,
--     with or without #destination) jump to that note, or to that result,
--     inside the book; if that note is not in the book, they stay links to
--     GitHub;
--   * other links (web pages, e-mail) are kept as they are.
--
-- Usage, from the repository root, after make_book.py and before LaTeX
-- (make book does this):
--     texlua book_links.lua

local TEX = "book/blurbs.tex"
local OUT = "book/links.tex"
local NOTE_URL = "github%.com/vendramin/blurbs/blob/main/([%w_%-]+)%.pdf"

local function readfile(path)
  local f = io.open(path, "r")
  if not f then return nil end
  local s = f:read("a")
  f:close()
  return s
end

-- Notes in the book, in order, as make_book.py wrote them.
local tex = readfile(TEX)
if not tex then
  io.stderr:write("book_links.lua: no " .. TEX .. "; run make_book.py first.\n")
  os.exit(1)
end
local names = {}
for line in tex:gmatch("[^\n]+") do
  local name = line:match("^\\blurb{%d+}{.*}{([%w_%-]+)}%s*$")
  if name then names[#names + 1] = name end
end

-- Object numbers of the pages, in page order.
local function page_objnums(doc)
  local list = {}
  local function walk(node)
    local kids = node.Kids
    if not kids then return end
    for i = 1, #kids do
      local _, _, objnum = pdfe.getfromarray(kids, i)
      local kid = kids[i]
      if kid.Type == "Pages" then walk(kid) else list[#list + 1] = objnum end
    end
  end
  walk(pdfe.getcatalog(doc).Pages)
  return list
end

-- A destination array -> {page, left, top}.
local function read_dest(arr, pageindex, height)
  local _, _, objnum = pdfe.getfromarray(arr, 1)
  local page = pageindex[objnum]
  if not page then return nil end
  local kind, left, top = arr[2], nil, nil
  if kind == "XYZ" then left, top = arr[3], arr[4]
  elseif kind == "FitH" or kind == "FitBH" then top = arr[3]
  end
  return {page = page, left = tonumber(left) or 0, top = tonumber(top) or height}
end

-- Named destinations of a document.
local function named_dests(doc, pageindex, height)
  local dests = {}
  local function walk(node)
    local arr = node.Names
    if arr then
      for i = 1, #arr, 2 do
        local value = arr[i + 1]
        if pdfe.type(value) == "pdfe.dictionary" then value = value.D end
        if value and pdfe.type(value) == "pdfe.array" then
          dests[arr[i]] = read_dest(value, pageindex, height)
        end
      end
    end
    local kids = node.Kids
    if kids then for i = 1, #kids do walk(kids[i]) end end
  end
  local cat = pdfe.getcatalog(doc)
  if cat.Names and cat.Names.Dests then walk(cat.Names.Dests) end
  return dests
end

-- Read every note: page count, links per page, destinations.
local notes, first = {}, {}
local page = 1                          -- the first note starts on page 1
for _, name in ipairs(names) do
  local doc = pdfe.open(name .. ".pdf")
  if not doc then
    io.stderr:write("book_links.lua: cannot read " .. name .. ".pdf\n")
    os.exit(1)
  end
  local pages = pdfe.getpages(doc)
  local objnums = page_objnums(doc)
  local pageindex = {}
  for i, n in ipairs(objnums) do pageindex[n] = i end
  local box = pdfe.getbox(pages[1], "MediaBox")
  local height = box and box[4] or 792
  local links = {}
  for p = 1, #pages do
    local annots = pages[p].Annots
    if annots then
      for i = 1, #annots do
        local a = annots[i]
        if a.Subtype == "Link" and a.Rect then
          local r = a.Rect
          local x1, y1 = math.min(r[1], r[3]), math.min(r[2], r[4])
          local x2, y2 = math.max(r[1], r[3]), math.max(r[2], r[4])
          local link = {page = p, x = x1, y = y1, w = x2 - x1, h = y2 - y1}
          local act = a.A
          if act and act.S == "URI" then
            link.uri = act.URI
          elseif act and act.S == "GoTo" and type(act.D) == "string" then
            link.dest = act.D
          elseif act and act.S == "GoTo" and act.D then
            link.explicit = read_dest(act.D, pageindex, height)
          elseif a.Dest and type(a.Dest) == "string" then
            link.dest = a.Dest
          elseif a.Dest then
            link.explicit = read_dest(a.Dest, pageindex, height)
          end
          links[#links + 1] = link
        end
      end
    end
  end
  notes[name] = {start = page, npages = #pages, links = links, height = height,
                 dests = named_dests(doc, pageindex, height)}
  first[name] = page
  page = page + #pages
  pdfe.close(doc)
end

-- Destinations used in the book get short names: nl.1, nl.2, ...
local destid, destlist = {}, {}
local function dest_name(note, d)
  local key = note .. "\0" .. d.page .. "\0" .. d.left .. "\0" .. d.top
  if not destid[key] then
    destlist[#destlist + 1] = {note = note, d = d}
    destid[key] = "nl." .. #destlist
  end
  return destid[key]
end

local function hex(s)
  return (s:gsub(".", function(c) return string.format("%02X", c:byte()) end))
end

local function num(x) return string.format("%.3f", x) end

-- What to draw on each book page.
local perpage = {}
local function add(bookpage, s)
  perpage[bookpage] = perpage[bookpage] or {}
  table.insert(perpage[bookpage], s)
end

local counts = {inside = 0, between = 0, web = 0, dropped = 0}
for _, name in ipairs(names) do
  local note = notes[name]
  for _, l in ipairs(note.links) do
    local action
    if l.uri then
      local other = l.uri:match(NOTE_URL)
      local frag = l.uri:match("#(.+)$")
      if other and notes[other] then
        local d = frag and notes[other].dests[frag]
                  or {page = 1, left = 0, top = notes[other].height}
        if not frag or notes[other].dests[frag] then
          action = "/S/GoTo/D(" .. dest_name(other, d) .. ")"
          counts.between = counts.between + 1
        end
      end
      if not action then
        action = "/S/URI/URI<" .. hex(l.uri) .. ">"
        counts.web = counts.web + 1
      end
    else
      local d = l.explicit or (l.dest and note.dests[l.dest])
      if d then
        action = "/S/GoTo/D(" .. dest_name(name, d) .. ")"
        counts.inside = counts.inside + 1
      else
        counts.dropped = counts.dropped + 1
      end
    end
    if action then
      add(note.start + l.page - 1, string.format(
        "\\put(%s,%s){\\pdfannot width %sbp height %sbp depth 0pt"
        .. "{/Subtype/Link/Border[0 0 0]/A<<%s>>}}",
        num(l.x), num(l.y), num(l.w), num(l.h), action))
    end
  end
end
for i, e in ipairs(destlist) do
  add(notes[e.note].start + e.d.page - 1, string.format(
    "\\put(%s,%s){\\pdfdest name{nl.%d} xyz}", num(e.d.left), num(e.d.top), i))
end

-- Write book/links.tex: one macro per page, called on that page.
local out = assert(io.open(OUT, "w"))
out:write("% Generated by book_links.lua from the PDFs of the notes.\n")
out:write("% Do not edit: make book writes it again.\n")
local bookpages = {}
for p in pairs(perpage) do bookpages[#bookpages + 1] = p end
table.sort(bookpages)
for _, p in ipairs(bookpages) do
  out:write("\\expandafter\\def\\csname booklinks@" .. p .. "\\endcsname{%\n")
  for _, s in ipairs(perpage[p]) do out:write(s, "%\n") end
  out:write("}\n")
end
out:close()
print(string.format("book_links.lua: %d links inside notes, %d between notes, "
  .. "%d web links; %d could not be placed.",
  counts.inside, counts.between, counts.web, counts.dropped))
