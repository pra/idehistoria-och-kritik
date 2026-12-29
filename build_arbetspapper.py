"""Build arbetspapper.html from arbetspapper.md (work papers for the B-uppsats)."""
import re
import sys

import markdown

src, dst = sys.argv[1], sys.argv[2]
text = open(src, encoding="utf-8").read()
title = re.search(r'^title: "(.*)"$', text, flags=re.M).group(1)
text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)  # drop YAML front matter
text = re.sub(r"<!--p:1 [^>]*-->\n*", "", text)


def page(m):
    n, img = m.group(1), m.group(2)
    return f'<span class="pg" id="s{n}" title="Originalets s. {n} ({img})">{n}</span>'


text = re.sub(r"<!--p:(\d+) img:(IMG_\d+)[^>]*-->", page, text)

body = markdown.markdown(
    text,
    extensions=["footnotes", "tables", "md_in_html", "attr_list", "toc"],
    extension_configs={
        "footnotes": {"BACKLINK_TITLE": "Tillbaka till texten", "SEPARATOR": "-"},
        "toc": {"toc_depth": "2-3", "title": "Innehåll"},
    },
    output_format="html",
)

# Table of contents built from h2/h3 (skip the subtitle h2 and the note).
heads = re.findall(r'<h([23]) id="([^"]+)">(.*?)</h\1>', body)
toc = ['<nav class="toc" aria-label="Innehåll"><h2>Innehåll</h2><ol>']
for lvl, hid, htitle in heads:
    if htitle.startswith("Fem kursarbeten"):
        continue
    cls = "sub" if lvl == "3" else ""
    toc.append(f'<li class="{cls}"><a href="#{hid}">{htitle}</a></li>')
toc.append("</ol></nav>")
body = body.replace('<div class="toc-here"></div>', "\n".join(toc), 1)
body = body.replace('<div class="footnote">', '<section class="footnote" aria-label="Noter"><h2>Noter</h2>', 1)
body = re.sub(r"(<section class=\"footnote\".*?)</div>\s*$", r"\1</section>", body, flags=re.S)

css = """
:root{--ink:#1d1b18;--muted:#6b645a;--paper:#fbf8f1;--rule:#d9d1c3;--accent:#7a3b1d;}
@media (prefers-color-scheme:dark){:root{--ink:#e9e4da;--muted:#a59d90;--paper:#1b1a18;--rule:#3a3732;--accent:#e0a37f;}}
*{box-sizing:border-box}
html{background:var(--paper);color:var(--ink)}
body{margin:0 auto;max-width:42rem;padding:3rem 1.5rem 6rem;font:1.06rem/1.68 "Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;
  hyphens:auto;-webkit-hyphens:auto;text-rendering:optimizeLegibility}
h1{font-size:2.1rem;line-height:1.15;margin:0 0 .2rem;font-weight:600;letter-spacing:.01em}
h1+h2{font-size:1.25rem;font-weight:400;font-style:italic;margin:0 0 1.5rem;color:var(--muted)}
h2{font-size:1.35rem;margin:3rem 0 .8rem;font-weight:600}
h3{font-size:1.1rem;margin:2.2rem 0 .6rem;font-weight:600}
h4{font-size:1rem;margin:1.8rem 0 .5rem;font-weight:600;font-style:italic}
h5{font-size:.98rem;margin:1.5rem 0 .4rem;font-weight:400;font-style:italic}
p{margin:0 0 .9rem;text-align:justify}
.byline{font-variant:small-caps;letter-spacing:.06em;font-size:1.1rem;margin:0 0 .3rem;text-align:left}
.meta{color:var(--muted);font-size:.92rem;text-align:left}
blockquote{hyphens:manual;-webkit-hyphens:manual;margin:1rem 0 1.2rem 1.5rem;padding:0;font-size:.97rem}
blockquote p{text-align:left}
a{color:var(--accent);text-decoration-thickness:1px;text-underline-offset:2px}
.editor-note{border-top:1px solid var(--rule);border-bottom:1px solid var(--rule);padding:.9rem 0 .2rem;margin:1.5rem 0 2rem;font-size:.9rem;color:var(--muted)}
.editor-note p{text-align:left}
.motto{margin:2rem 0 2rem 40%;font-style:italic;font-size:.95rem}
.motto p{text-align:left}
.lit p{text-align:left;padding-left:2em;text-indent:-2em;margin:.3rem 0}
.missing-note{border-left:3px solid var(--accent);padding:.2rem 0 .1rem .9rem;margin:1.2rem 0;font-size:.92rem}
.missing-note p{text-align:left}
.missing{color:var(--accent)}
.teacher-comment{border-left:3px solid var(--rule);padding:.2rem 0 .1rem 1rem;margin:1.5rem 0 2rem;font-size:.95rem}
.teacher-comment p{text-align:left}
ul{padding-left:1.2rem}
li{margin:.25rem 0}
.pg{position:relative;font:italic .72rem/1 Georgia,serif;color:var(--muted);user-select:none}
.pg::before{content:"s. "}
@media (min-width:62rem){.pg{position:absolute;left:calc(50% - 21rem - 3.8rem);width:3rem;text-align:right;margin-top:.45rem}}
@media (max-width:61.99rem){.pg{padding:0 .25rem;vertical-align:super}}
sup a{text-decoration:none;font-size:.78em;padding:0 .1em}
table{border-collapse:collapse;margin:1rem 0 1.4rem;font-size:.95rem}
td{padding:.15rem .6rem .15rem 0;vertical-align:top}
thead{display:none}
nav.toc{margin:1rem 0 2.5rem;font-size:.95rem}
nav.toc h2{font-size:1rem;margin:0 0 .4rem;text-transform:uppercase;letter-spacing:.08em;color:var(--muted)}
nav.toc ol{list-style:none;padding:0;margin:0}
nav.toc li{margin:.15rem 0}
nav.toc li.sub{padding-left:1.2rem;font-size:.92rem}
nav.toc a{text-decoration:none}
section.footnote{hyphens:manual;-webkit-hyphens:manual;margin-top:4rem;border-top:1px solid var(--rule);padding-top:1rem;font-size:.88rem;line-height:1.5}
section.footnote hr{display:none}
section.footnote p{text-align:left;margin:0 0 .4rem}
section.footnote li{margin-bottom:.5rem}
a.footnote-backref{text-decoration:none;margin-left:.3rem}
:target{scroll-margin-top:1.5rem}
li:target{background:color-mix(in srgb,var(--accent) 10%,transparent)}
@media print{.pg{position:static;vertical-align:super}nav.toc{display:none}body{max-width:none}}
"""

html = f"""<!DOCTYPE html>
<html lang="sv">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="author" content="Peter Antman">
<style>{css}</style>
</head>
<body>
<main>
{body}
</main>
</body>
</html>
"""
open(dst, "w", encoding="utf-8").write(html)
print("wrote", dst, len(html))
