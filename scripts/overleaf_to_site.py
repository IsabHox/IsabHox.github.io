#!/usr/bin/env python3
"""Convertit le CV Overleaf (moderncv + biblatex) en fichiers de données pour le site.

Usage : python scripts/overleaf_to_site.py <dossier-du-cv> <dossier-du-site>

Lit   <cv>/template.tex et <cv>/formated_bib.bib
Écrit <site>/_data/cv.yml et <site>/_data/publications.yml

Les liens supplémentaires des publications (code, données) se trouvent dans
<site>/_data/publication-extras.yml, indexés par la clé BibTeX.
Aucune dépendance en dehors de la bibliothèque standard de Python.
"""
import html
import json
import re
import sys
from pathlib import Path

TEX_NAME = "template.tex"
BIB_NAME = "formated_bib.bib"

# Sections du .tex à ne pas mettre sur le site (contacts de tiers, etc.)
SKIP_SECTIONS = {"reference contacts"}
# La section qui contient \printbibliography : remplacée par la liste du site
PUBLICATIONS_SECTION = "publications"
# Corrections automatiques de titres de sections
SECTION_TITLE_FIXES = {"Other certifiations": "Other certifications"}

# mot-clé biblatex -> type utilisé par le site
KEYWORD_TYPES = {
    "paper": "journal",
    "conf": "conference",
    "prep": "preprint",
    "intern": "inprep",
    "poster": "abstract",
    "dataset": "dataset",
    "software": "software",
    "thesis": "thesis",
}
ME = ("hoxha", "isabelle")


# ---------------------------------------------------------------- outils LaTeX
def strip_comments(text):
    out = []
    for line in text.splitlines():
        m = re.search(r"(?<!\\)%", line)
        out.append(line[: m.start()] if m else line)
    return "\n".join(out)


def read_group(s, i, open_ch="{", close_ch="}"):
    """s[i] doit être open_ch. Renvoie (contenu, indice après la fermeture)."""
    assert s[i] == open_ch, (s[i:i + 30])
    depth, j = 0, i
    while j < len(s):
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == open_ch:
            depth += 1
        elif c == close_ch:
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
        j += 1
    raise ValueError("accolade non fermée près de : " + s[i:i + 60])


def read_args(s, i, n):
    """Lit n arguments {…} (en sautant les espaces et un éventuel [..])."""
    args = []
    while len(args) < n:
        while i < len(s) and s[i] in " \t\n":
            i += 1
        if i < len(s) and s[i] == "[":
            _, i = read_group(s, i, "[", "]")
            continue
        g, i = read_group(s, i)
        args.append(g)
    return args, i


def latex_inline(s):
    """Convertit un fragment LaTeX en HTML simple."""
    s = s.strip()
    s = html.escape(s, quote=False)
    s = re.sub(r"\$([^$]*)\$", lambda m: re.sub(r"[\\^_{}]", "", m.group(1)), s)
    accents = {"'": "\u0301", "`": "\u0300", '"': "\u0308", "^": "\u0302", "~": "\u0303", "c": "\u0327"}
    s = re.sub(r"\{\\([\'`\"^~c])\{?(\w)\}?\}", lambda m: m.group(2) + accents[m.group(1)], s)
    s = re.sub(r"\\([\'`\"^~])\{?(\w)\}?", lambda m: m.group(2) + accents[m.group(1)], s)

    def repl_cmd(name, fn, nargs=1):
        nonlocal s
        while True:
            m = re.search(r"\\" + name + r"\s*\{", s)
            if not m:
                break
            args, end = read_args(s, m.end() - 1, nargs)
            s = s[: m.start()] + fn(*args) + s[end:]

    repl_cmd("href", lambda u, t: f'<a href="{u}">{t}</a>', 2)
    repl_cmd("url", lambda u: f'<a href="{u}">{u}</a>')
    repl_cmd("textcolor", lambda c, t: t, 2)
    repl_cmd("textit", lambda t: f"<em>{t}</em>")
    repl_cmd("emph", lambda t: f"<em>{t}</em>")
    repl_cmd("textbf", lambda t: f"<strong>{t}</strong>")
    s = re.sub(r"\\(newline|linebreak|par|noindent|large|small|centering)\b(\{\})?", " ", s)
    s = s.replace("\\\\", " ")
    s = s.replace("---", "\u2014").replace("--", "\u2013")
    s = s.replace("\\&amp;", "&amp;").replace("\\%", "%").replace("\\_", "_").replace("\\#", "#").replace("~", "\u00a0")
    s = re.sub(r"\\[a-zA-Z]+\*?", "", s)  # commandes restantes
    s = s.replace("{", "").replace("}", "")
    # guillemets droits "…" -> “…” (comme \MakeOuterQuote)
    s = re.sub(r'"([^"]*)"', "\u201c\\1\u201d", s)
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s+([,.;:])", r"\1", s)
    return s


def split_items(block):
    """Contenu d'un environnement itemize -> liste de (texte, [sous-éléments])."""
    items, depth, cur, i = [], 0, None, 0
    while i < len(block):
        if block.startswith("\\begin{itemize}", i):
            depth += 1
        elif block.startswith("\\end{itemize}", i):
            depth -= 1
        elif depth == 0 and block.startswith("\\item", i) and not block[i + 5:i + 6].isalpha():
            if cur is not None:
                items.append(cur)
            cur = ""
            i += 5
            continue
        if cur is not None:
            cur += block[i]
        i += 1
    if cur is not None:
        items.append(cur)
    out = []
    for it in items:
        m = re.search(r"\\begin\{itemize\}", it)
        if m:
            inner, _ = extract_env(it, m.start())
            out.append((latex_inline(it[: m.start()]), [t for t, _ in split_items(inner)]))
        else:
            out.append((latex_inline(it), []))
    return out


def extract_env(s, start):
    """s[start:] commence par \\begin{itemize}. Renvoie (contenu, fin)."""
    i, depth = start, 0
    while i < len(s):
        if s.startswith("\\begin{itemize}", i):
            depth += 1
            i += len("\\begin{itemize}")
            continue
        if s.startswith("\\end{itemize}", i):
            depth -= 1
            if depth == 0:
                return s[start + len("\\begin{itemize}"): i], i + len("\\end{itemize}")
            i += len("\\end{itemize}")
            continue
        i += 1
    raise ValueError("itemize non fermé")


def flatten(items):
    out = []
    for text, subs in items:
        if subs:
            label = text.rstrip(":").replace(" level", "")
            out += [f"{label}: {s}" for s in subs]
        elif text:
            out.append(text)
    return out


WHEN_RE = re.compile(
    r"^(since \d{4}|(?:[A-Z][a-z]{2,4}\.? )?\d{4}(?:\s*[-\u2013]\s*(?:\d{4}|present))?)\s*[:,]\s*(.+)$")


def item_entry(text):
    """Un élément de liste -> entrée datée quand c'est possible."""
    e = {}
    m = WHEN_RE.match(text)
    if m:
        e["when"], text = m.group(1).replace("-", "\u2013"), m.group(2)
    else:
        m = re.match(r"^(.*?)\s(\d{4}):\s*(.+)$", text)          # "Conférence 2025: titre"
        if m:
            return {"when": m.group(2), "title": m.group(1).rstrip(","), "desc": m.group(3)}
        m = re.match(r"^(.*?),?\s(\d{4})$", text)                  # "…, Besançon, 2026"
        if m:
            e["when"], text = m.group(2), m.group(1)
    m = re.match(r"^(\u201c[^\u201d]+\u201d),?\s*(.+)$", text)      # "“Titre” Lieu"
    if m:
        e.update(title=m.group(2), desc=m.group(1))
        return e
    m = re.match(r"^([^()]{2,40}) \(([^)]+)\),\s*(.+)$", text)     # "Nom (Institution), détails"
    if m:
        e.update(title=m.group(1), org=m.group(2), desc=m.group(3))
        return e
    m = re.match(r"^(.{2,60}?):\s+(.+)$", text)                     # "Intitulé: détails"
    if m and "when" not in e:
        e.update(title=m.group(1), desc=m.group(2))
        return e
    e["title"] = text
    return e


def description(arg):
    """Argument 6 de \\cventry -> (desc, items)."""
    items = []
    m = re.search(r"\\begin\{itemize\}", arg)
    if m:
        inner, end = extract_env(arg, m.start())
        items = flatten(split_items(inner))
        arg = arg[: m.start()] + " " + arg[end:]
    lines = [latex_inline(x) for x in re.split(r"\\newline(?:\{\})?|\\\\", arg)]
    lines = [x for x in lines if x]
    desc = lines[0] if lines else ""
    items = lines[1:] + items
    return desc, items


def clean_when(w):
    return latex_inline(w).replace("-", "\u2013")


def slug(t):
    t = re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
    return t or "section"


# ---------------------------------------------------------------- CV (.tex)
TOKEN = re.compile(
    r"\\(section|subsection|cventry|cvitemwithcomment|cvitem|cvlistitem|begin\{itemize\}|printbibliography|"
    r"renewcommand|nocite|makecvtitle|newpage|clearpage)(?![A-Za-z])\*?")


def parse_tex(tex):
    body = tex.split("\\begin{document}", 1)[1].split("\\end{document}", 1)[0]
    body = strip_comments(body)
    sections, sec, grp = [], None, None
    pos = 0

    def add_text(chunk):
        txt = latex_inline(chunk)
        if txt and sec is not None and not sec.get("skip"):
            sec.setdefault("text", [])
            sec["text"].append(txt)

    def target():
        if grp is not None:
            return grp["entries"]
        sec.setdefault("entries", [])
        return sec["entries"]

    while True:
        m = TOKEN.search(body, pos)
        add_text(body[pos: m.start()] if m else body[pos:])
        if not m:
            break
        cmd, i = m.group(1), m.end()
        if cmd == "section":
            (title,), i = read_args(body, i, 1)
            title = latex_inline(title)
            title = SECTION_TITLE_FIXES.get(title, title)
            sec = {"title": title, "id": slug(title)}
            if title.lower() in SKIP_SECTIONS:
                sec["skip"] = True
            if title.lower() == PUBLICATIONS_SECTION:
                sec["publications"] = True
            sections.append(sec)
            grp = None
        elif cmd == "subsection":
            (title,), i = read_args(body, i, 1)
            grp = {"subtitle": latex_inline(title), "entries": []}
            if sec is not None and not sec.get("publications"):
                sec.setdefault("groups", []).append(grp)
        elif cmd == "cventry":
            a, i = read_args(body, i, 6)
            desc, items = description(a[5])
            e = {"when": clean_when(a[0]), "title": latex_inline(a[1]), "org": latex_inline(a[2]),
                 "place": ", ".join(x for x in (latex_inline(a[3]), latex_inline(a[4])) if x),
                 "desc": desc, "items": items}
            target().append({k: v for k, v in e.items() if v})
        elif cmd == "cvitemwithcomment":
            a, i = read_args(body, i, 3)
            target().append({"when": clean_when(a[0]), "title": latex_inline(a[1]), "side": latex_inline(a[2])})
        elif cmd == "cvitem":
            a, i = read_args(body, i, 2)
            text = latex_inline(a[1])
            parts = re.split(r"\s+-\s+", text, maxsplit=1)
            e = {"when": clean_when(a[0]), "title": parts[0]}
            if len(parts) > 1:
                e["desc"] = parts[1][:1].upper() + parts[1][1:]
            target().append({k: v for k, v in e.items() if v})
        elif cmd == "cvlistitem":
            (t,), i = read_args(body, i, 1)
            target().append({"title": latex_inline(t)})
        elif cmd == "begin{itemize}":
            inner, i = extract_env(body, m.start())
            for text, subs in split_items(inner):
                e = item_entry(text)
                if subs:
                    e["items"] = subs
                if sec is not None:
                    target().append(e)
        elif cmd == "printbibliography":
            if i < len(body) and body[i] == "[":
                _, i = read_group(body, i, "[", "]")
        elif cmd == "renewcommand":
            a, i = read_args(body, i, 2)
        elif cmd == "nocite":
            a, i = read_args(body, i, 1)
        pos = i

    out = []
    for s in sections:
        if s.get("skip"):
            continue
        s.pop("skip", None)
        if s.get("text"):
            s["text"] = " ".join(s["text"])
        if s.get("groups"):
            s["groups"] = [g for g in s["groups"] if g["entries"]]
        if s.get("entries") or s.get("groups") or s.get("text") or s.get("publications"):
            out.append(s)
    return out


# ---------------------------------------------------------------- publications (.bib)
def parse_bib(text):
    text = strip_comments(text)
    entries, i = [], 0
    while True:
        m = re.compile(r"@(\w+)\s*\{").search(text, i)
        if not m:
            break
        body, i = read_group(text, m.end() - 1)
        key, _, rest = body.partition(",")
        fields, j = {}, 0
        while j < len(rest):
            fm = re.compile(r"\s*([A-Za-z_]+)\s*=\s*").match(rest, j)
            if not fm:
                j += 1
                continue
            name, j = fm.group(1).lower(), fm.end()
            if rest[j] == "{":
                val, j = read_group(rest, j)
            elif rest[j] == '"':
                k = rest.index('"', j + 1)
                val, j = rest[j + 1:k], k + 1
            else:
                vm = re.compile(r"[^,\s}]+").match(rest, j)
                val, j = vm.group(0), vm.end()
            if name in fields and name == "keywords":
                fields[name] += "," + val
            else:
                fields[name] = val
        entries.append({"type": m.group(1).lower(), "key": key.strip(), **fields})
    return entries


def bib_text(s):
    return latex_inline(s or "")


def short_name(n):
    n = n.strip()
    if n.lower() == "others":
        return None
    if n.startswith("{") and n.endswith("}"):                       # nom d'organisation entre accolades
        return bib_text(n)
    n = bib_text(n)
    if " " not in n and "," not in n:
        return n
    if "," in n:
        last, first = [x.strip() for x in n.split(",", 1)]
    else:
        parts = n.split()
        first, last = " ".join(parts[:-1]), parts[-1]
    inits = []
    for w in first.split():
        sub = [p for p in w.split("-") if p]
        inits.append("-".join(p[0] + "." if not p.endswith(".") else p for p in sub))
    return f"{last}, {' '.join(inits)}".strip().rstrip(",")


def is_me(n):
    low = n.lower()
    return ME[0] in low


def authors(raw):
    raw = raw.strip()
    names = [x for x in re.split(r"\s+and\s+", raw) if x.strip()]
    others = any(x.strip().lower() == "others" for x in names)
    names = [short_name(x) for x in names]
    names = [x for x in names if x]
    if len(names) > 12:
        me = [n for n in names if is_me(n)]
        keep = names[:2] + ["\u2026"] + me + ["\u2026", names[-1]]
        if me and (me[0] in names[:2]):
            keep = names[:2] + ["\u2026", names[-1]]
        return ", ".join(keep[:-1]) + ", " + keep[-1]
    if others:
        return ", ".join(names) + ", et al."
    if len(names) == 1:
        return names[0]
    return ", ".join(names[:-1]) + ", & " + names[-1]


def pub_type(e):
    kws = [k.strip().lower() for k in e.get("keywords", "").split(",")]
    for k in kws:
        if k in KEYWORD_TYPES:
            return KEYWORD_TYPES[k]
    return None


def venue(e):
    parts = []
    main = e.get("journal") or e.get("booktitle") or ""
    if main:
        parts.append(bib_text(main))
    if e.get("volume"):
        parts.append(bib_text(e["volume"]))
    if e.get("pages"):
        parts.append(bib_text(e["pages"]))
    if e.get("school"):
        parts.append(bib_text(e["school"]))
    if e.get("address") and e.get("booktitle"):
        parts.append(bib_text(e["address"]))
    if e.get("eprint") and e.get("archiveprefix"):
        parts.append(f"{bib_text(e['archiveprefix'])}:{e['eprint']}")
    v = ", ".join(p for p in parts if p)
    note = bib_text(e.get("note", ""))
    if note and note.lower() not in ("source code", "dataset", "software repository", "project repository", "dataset repository"):
        v = f"{v}. {note}" if v else note
    return v


def parse_pubs(bib, extras):
    pubs = []
    for e in parse_bib(bib):
        t = pub_type(e)
        if not t:
            continue
        p = {"key": e["key"], "type": t, "authors": authors(e.get("author", "")),
             "year": int(re.sub(r"\D", "", e.get("year", "0")) or 0),
             "title": bib_text(e.get("title", "")), "venue": venue(e)}
        doi = (e.get("doi") or "").strip()
        url = (e.get("url") or "").strip()
        if not doi and re.match(r"^10\.\d+/", url):
            doi, url = url, ""
        doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi)
        if doi:
            p["doi"] = doi
        if url:
            p["pdf" if url.lower().split("#")[0].endswith(".pdf") else "link"] = url
        p.update(extras.get(e["key"], {}))
        pubs.append({k: v for k, v in p.items() if v not in ("", None)})
    return pubs


# ---------------------------------------------------------------- YAML (JSON est du YAML valide)
def dump_yaml(obj, header):
    return header + "\n" + json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


def load_simple_yaml(path):
    """Lit publication-extras.yml : clé:\\n  champ: valeur."""
    out, cur = {}, None
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line.startswith(" "):
            cur = line.split(":", 1)[0].strip()
            out[cur] = {}
        elif cur:
            k, _, v = line.strip().partition(":")
            out[cur][k.strip()] = v.strip().strip('"')
    return out


def main(cv_dir, site_dir):
    cv_dir, site_dir = Path(cv_dir), Path(site_dir)
    tex = (cv_dir / TEX_NAME).read_text(encoding="utf-8")
    bib = (cv_dir / BIB_NAME).read_text(encoding="utf-8")
    data = site_dir / "_data"
    extras = load_simple_yaml(data / "publication-extras.yml")
    sections = parse_tex(tex)
    pubs = parse_pubs(bib, extras)
    head = "# FICHIER GÉNÉRÉ AUTOMATIQUEMENT depuis le CV Overleaf : ne pas modifier ici,\n# modifie plutôt le CV dans Overleaf."
    (data / "cv.yml").write_text(dump_yaml({"sections": sections}, head), encoding="utf-8")
    (data / "publications.yml").write_text(dump_yaml(pubs, head), encoding="utf-8")
    print(f"cv.yml : {len(sections)} sections ; publications.yml : {len(pubs)} références")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
