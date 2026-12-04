"""Build the website: site/index.html plus meshes and still images.

The words come from docs/src/*.md, the numbers from out/model.json, the 3D parts from cad/exports
(converted to indexed JSON meshes, one file per satellite).
three.js and the fonts are self-hosted from site/vendor/ (MIT and SIL OFL licences alongside).
"""
import html
import json
import os
import re
import shutil
import sys

import markdown

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import content as K  # noqa: E402

THREE = os.environ.get("EO_THREE_SRC", "vendor/three.min.js")
URL = "https://xlt.pw/cold-sky/"
DESC = "A gigawatt of AI compute in orbit, sized and costed: radiator physics, heat budget, fleet economics against ground data centers, and a proof plan."
TITLE = "Cold Sky"

HEAD_CSS = """:root{--paper:#f4f6f8;--card:#fff;--ink:#131a26;--mute:#5b6573;--line:#dfe4ea;--heat:#f47230;
--display:"Big Shoulders Display","Arial Narrow",sans-serif;--body:"Atkinson Hyperlegible Next","Atkinson Hyperlegible",system-ui,sans-serif;--mono:"Atkinson Hyperlegible Mono",ui-monospace,Menlo,monospace}
/* layout: one reading column (46rem) with a sticky contents rail from 1000px; 16px gutters on phones; figures sit in cards on the page plane */
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){color-scheme:dark;--paper:#0a0f18;--card:#131a26;--ink:#e9eef5;--mute:#98a3b3;--line:#253044;--heat:#e76624}}
:root[data-theme="dark"]{color-scheme:dark;--paper:#0a0f18;--card:#131a26;--ink:#e9eef5;--mute:#98a3b3;--line:#253044;--heat:#e76624}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-padding-top:4.5rem}
body{margin:0;background:var(--paper);color:var(--ink);font:400 1.0625rem/1.6 var(--body)}
a{color:inherit;text-decoration-color:var(--heat);text-decoration-thickness:2px;text-underline-offset:3px}
:focus-visible{outline:2px solid var(--heat);outline-offset:2px}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}"""

SHELL_CSS = """:root{--s1:#257de0;--s2:#f47230;--s3:#00b894;--n1:#7b8594;--n2:#c3cad3;--grid:#e7eaee;--axis:#c2c8d0}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--s1:#338ced;--s2:#e76624;--s3:#00a888;--n1:#8a94a3;--n2:#4a5567;--grid:#253044;--axis:#475366}}
:root[data-theme="dark"]{--s1:#338ced;--s2:#e76624;--s3:#00a888;--n1:#8a94a3;--n2:#4a5567;--grid:#253044;--axis:#475366}
.bar{position:sticky;top:0;z-index:20;display:flex;align-items:center;gap:.75rem;padding:.55rem 1rem;background:var(--paper);border-bottom:1px solid var(--line)}
.mark{font:800 1.55rem/1 var(--display);letter-spacing:.05em;text-decoration:none;white-space:nowrap;flex:none}
.where{font:400 .78rem var(--mono);color:var(--mute);text-transform:uppercase;letter-spacing:.06em;margin-right:auto;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.menu{font:600 .85rem var(--body);padding:.5rem .8rem;border:1px solid var(--ink);background:none;color:inherit;border-radius:2px;min-height:44px;cursor:pointer}
.toc{display:none;padding:.5rem 1rem 1rem;border-bottom:1px solid var(--line);background:var(--paper)}
.toc.open{display:block;position:sticky;top:3.55rem;z-index:19;max-height:calc(100vh - 3.55rem);overflow:auto}
.toc ol{list-style:none;margin:0;padding:0;counter-reset:n -1}
.toc li{counter-increment:n;border-bottom:1px solid var(--line)}
.toc a{display:grid;grid-template-columns:2.2rem 1fr;padding:.65rem 0;text-decoration:none}
.toc a::before{content:counter(n,decimal-leading-zero);font:400 .78rem var(--mono);color:var(--mute);padding-top:.25rem}
.toc a b{font:600 1.15rem/1.2 var(--display);letter-spacing:.03em;text-transform:uppercase}
.toc a span{grid-column:2;font-size:.85rem;color:var(--mute);line-height:1.35}
.toc a[aria-current]{box-shadow:inset 3px 0 0 var(--heat);padding-left:.6rem}
.toc .rev{font:400 .72rem/1.5 var(--mono);color:var(--mute);margin:1rem 0 0}
main{padding:0 1rem 4rem;max-width:46rem;margin:0 auto}
@media (min-width:1000px){.menu{display:none}.shell{display:grid;grid-template-columns:16rem minmax(0,1fr);gap:3rem;max-width:72rem;margin:0 auto;padding:0 1.5rem}
.toc,.toc.open{display:block;position:sticky;top:3.55rem;align-self:start;max-height:calc(100vh - 3.55rem);overflow:auto;border:0;padding:1.5rem 0}
.toc a span{display:none}.toc a{padding:.4rem 0}main{margin:0;padding:0 0 5rem;max-width:50rem}}"""

PROSE_CSS = """.page{padding-top:2rem}
.eyebrow{font:400 .78rem var(--mono);color:var(--mute);text-transform:uppercase;letter-spacing:.08em;margin:0 0 .7rem}
h1{font:800 clamp(2.5rem,10vw,4.4rem)/.95 var(--display);text-transform:uppercase;letter-spacing:.01em;margin:0 0 1.1rem;text-wrap:balance}
.lede{font-size:1.2rem;line-height:1.5;margin:0 0 1.5rem;max-width:38rem}
.onpage{list-style:none;display:flex;flex-wrap:wrap;gap:.35rem 1rem;padding:.8rem 0;margin:0 0 .5rem;border-top:1px solid var(--line);border-bottom:1px solid var(--line);font-size:.85rem}
.onpage li{margin:0}
h2{font:600 1.8rem/1.08 var(--display);text-transform:uppercase;letter-spacing:.02em;margin:3rem 0 .9rem;padding-top:.9rem;position:relative;text-wrap:balance}
h2::before{content:"";position:absolute;top:0;left:0;width:2.5rem;height:3px;background:var(--heat)}
p,ul,ol{margin:0 0 1rem}
main li{margin-bottom:.45rem}
code{font:400 .86em var(--mono);background:var(--card);border:1px solid var(--line);padding:.05em .3em;border-radius:2px;overflow-wrap:anywhere}
pre{background:var(--card);border:1px solid var(--line);padding:1rem;overflow-x:auto;font:400 .82rem/1.55 var(--mono)}
pre code{border:0;padding:0;background:none;overflow-wrap:normal}
.tw{overflow-x:auto;margin:0 0 1rem;border-top:2px solid var(--ink)}
table{border-collapse:collapse;width:100%;font-size:.9rem;line-height:1.4}
th{font:400 .7rem var(--mono);text-transform:uppercase;letter-spacing:.05em;color:var(--mute);text-align:left;padding:.55rem .9rem .55rem 0;vertical-align:bottom}
td{padding:.55rem .9rem .55rem 0;border-top:1px solid var(--line);vertical-align:top;min-width:5.5rem}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.note{font-size:.85rem;color:var(--mute)}
.cite{font:400 .68rem var(--mono);vertical-align:super;line-height:0;text-decoration:none;color:var(--mute);padding:0 .12em}
.pager{display:flex;justify-content:space-between;gap:1rem;margin-top:3.5rem;padding-top:1rem;border-top:2px solid var(--ink)}
.pager a{text-decoration:none;font:600 1.25rem/1.15 var(--display);text-transform:uppercase}
.pager a:last-child{text-align:right;margin-left:auto}
.pager small{display:block;font:400 .7rem var(--mono);color:var(--mute);letter-spacing:.06em}
.credit{max-width:72rem;margin:0 auto;padding:1.5rem 1rem 3rem;font-size:.85rem;color:var(--mute);border-top:1px solid var(--line)}
.src{padding-left:1.6rem;font-size:.9rem}.src li{margin-bottom:.7rem}.src span{color:var(--mute)}"""

HOME_CSS = """.hero h1{font-size:clamp(3.1rem,13.5vw,6.4rem);margin-bottom:1.3rem}
.hero h1 em{font-style:normal;box-shadow:inset 0 -.11em 0 var(--heat)}
.hero-fig{margin:2rem 0 1rem;padding:0}
.hero-fig svg{display:block;width:100%;height:auto}
.hero-fig .ctls{padding:0 3px}
.hero-fig .hl{font:400 3.3px var(--mono);fill:var(--mute)}
.hero-fig .out{display:block;font-size:.95rem;line-height:1.45;border-left:3px solid var(--s1);padding-left:.8rem;margin:1rem 0 1.2rem;min-height:7.5rem}
.stats{display:grid;grid-template-columns:repeat(2,1fr);gap:1.4rem 1.2rem;margin:2.5rem 0 1rem}
.stats div{border-top:2px solid var(--ink);padding-top:.5rem}
.stats b{display:block;font:700 clamp(1.9rem,7.5vw,2.7rem)/1.05 var(--body)}
.stats span{display:block;font-size:.88rem;color:var(--mute);line-height:1.35;margin-top:.35rem}
@media (min-width:760px){.stats{grid-template-columns:repeat(4,1fr)}}
.paths{border-top:2px solid var(--ink);margin:0 0 1rem}
.paths a{display:grid;grid-template-columns:2.6rem 1fr;gap:.15rem .4rem;padding:1rem 0;border-bottom:1px solid var(--line);text-decoration:none}
.paths i{font:400 .78rem var(--mono);font-style:normal;color:var(--mute);padding-top:.4rem}
.paths b{font:600 1.55rem/1.1 var(--display);text-transform:uppercase;letter-spacing:.02em}
.paths span{grid-column:2;color:var(--mute);font-size:.95rem;line-height:1.4}
.map{list-style:none;padding:0;border-top:2px solid var(--ink);font-size:.92rem}
.map>li{padding:.7rem 0;border-bottom:1px solid var(--line);margin:0}
.map b{font:600 1.1rem var(--display);text-transform:uppercase;letter-spacing:.03em}
.map span{display:block;color:var(--mute);font-size:.85rem;line-height:1.5}
.map span a{white-space:nowrap}
.status{font-size:.9rem;border:1px solid var(--line);border-left:3px solid var(--heat);padding:.8rem 1rem;background:var(--card);margin-top:2rem}"""

FIG_CSS = """.fig{margin:1.6rem 0 2rem;padding:1rem;background:var(--card);border:1px solid var(--line);border-radius:4px}
.fig h3{font:400 .72rem/1.4 var(--mono);text-transform:uppercase;letter-spacing:.08em;color:var(--mute);margin:0 0 .9rem}
.fig figcaption{font-size:.84rem;color:var(--mute);margin-top:.8rem;line-height:1.45}
.ctls{display:grid;gap:.9rem;margin-bottom:1.1rem}
@media (min-width:640px){.ctls{grid-template-columns:1fr 1fr;align-items:end}}
.ctl{display:block;min-width:0}
.ctl-l{display:flex;justify-content:space-between;gap:1rem;font-size:.85rem;margin-bottom:.3rem}
.ctl output{font:600 .88rem var(--mono);white-space:nowrap}
.ctl input[type=range]{width:100%;accent-color:var(--heat);height:2rem;margin:0}
.ctl select{width:100%;font:inherit;font-size:.95rem;padding:.5rem;background:var(--card);color:inherit;border:1px solid var(--axis);border-radius:2px;min-height:44px}
.seg{display:flex;flex-wrap:wrap;gap:.4rem}
.seg button{font:inherit;font-size:.84rem;padding:.4rem .7rem;min-height:40px;background:none;color:inherit;border:1px solid var(--axis);border-radius:2px;cursor:pointer}
.seg button[aria-pressed=true]{background:var(--ink);color:var(--paper);border-color:var(--ink)}
.out{display:grid;grid-template-columns:repeat(auto-fit,minmax(9.5rem,1fr));gap:.9rem 1.2rem;margin-bottom:1.1rem}
.out:empty{display:none}
.tile{border-top:2px solid var(--ink);padding-top:.4rem}
.tile span{display:block;font:400 .7rem/1.4 var(--mono);text-transform:uppercase;letter-spacing:.05em;color:var(--mute)}
.tile b{display:block;font:700 1.4rem/1.25 var(--body)}
.tile small{display:block;font-size:.8rem;color:var(--mute);line-height:1.35}
.plot svg{display:block;overflow:visible}
.plot text{font:400 12px var(--body);fill:var(--mute)}
.plot .lab{fill:var(--ink);font-size:13px}
.plot .val{fill:var(--ink);font-weight:600;font-variant-numeric:tabular-nums}
.legend{display:flex;flex-wrap:wrap;gap:.3rem 1rem;font-size:.82rem;margin-bottom:.7rem}
.legend i{display:inline-block;width:.72rem;height:.72rem;border-radius:2px;margin-right:.35rem;vertical-align:-.04rem}
.legend i.ln{height:3px;width:1rem;vertical-align:.25rem}
.tv{margin-top:.6rem;font-size:.85rem}.tv summary{cursor:pointer;color:var(--mute);padding:.5rem 0}
.tip{position:fixed;z-index:50;pointer-events:none;background:var(--ink);color:var(--paper);padding:.45rem .6rem;border-radius:3px;font-size:.8rem;line-height:1.4;max-width:17rem}
.tip-t{opacity:.75}.tip-r b{margin-right:.35rem}.tip-r span{opacity:.8}
.tip-r i{display:inline-block;width:.8rem;height:3px;margin-right:.35rem;vertical-align:.22rem}
.scale{display:flex;flex-wrap:wrap;justify-content:space-between;font:400 .7rem var(--mono);color:var(--mute);margin-top:.6rem}
.scale i{flex:0 0 100%;height:8px;border-radius:2px;margin-bottom:.25rem}
.fig canvas{display:block;max-width:100%}
.stage{background:var(--paper);border:1px solid var(--line);border-radius:3px;overflow:hidden;margin-bottom:1rem}
.stage img{display:block;width:100%;height:auto}
.stage canvas{cursor:grab}
.viewer .out{display:block;font-size:.9rem;min-height:3.4rem;border-top:2px solid var(--ink);padding-top:.5rem;margin:0}
.viewer .out b{display:block}.viewer .out span{display:block;color:var(--mute);font-size:.84rem;line-height:1.4}
.bom button{font:inherit;background:none;border:0;color:inherit;text-align:left;padding:0;cursor:pointer;text-decoration:underline;text-decoration-color:var(--axis);text-underline-offset:3px}
.bom .id{font:400 .78rem var(--mono);color:var(--mute);white-space:nowrap;min-width:0}
.bom .more td{background:var(--paper);font-size:.84rem;color:var(--mute);padding:.6rem .8rem}
.bom .more span{display:block}"""

WIDGETS = {
    "radiator": ("Radiator calculator", "The reference model with your inputs: coolant warms 15 °C through the chips, the surface runs 4 °C below the coolant, fins and view to space at 87%. Station and AI1 values are published totals divided by area."),
    "gains": ("Heat absorbed by the 330 m² radiator", "Hot Earth, one face toward Earth, 2° pointing error. The table below carries the same figures."),
    "bridge": ("Radiator area, from ideal to built", "Each bar adds one real-world effect to the one above it."),
    "montecarlo": ("Simulated: heat rejection at year 7 across 40,000 model runs", "Simulated. Nine inputs were drawn from assumed ranges. Columns left of the line need the computer to throttle."),
    "transient": ("Coolant temperature into the computer through the worst orbit of the year", "One lumped thermal mass of 1.4 MJ/K. Year 7, hot Earth, 3% of heat pipes dead."),
    "powerlife": ("Solar array output over the design life", "A fade of 3.1% a year with the yearly swing in the Sun's distance on top."),
    "mass": ("Launch mass by build", "All bars share one scale. Hover or focus a segment for its mass."),
    "breakeven": ("One satellite against the ground, everything except chips", "The ground bill grows with life because the building and its running costs are paid by the year."),
    "forward": ("Cost per kW of compute per year, by year of order", "Scenarios drawn for this project. Seven-year satellite life. Chips excluded on both sides."),
    "fleet": ("One gigawatt, orbit against ground", "Seven years of service. Orbit bars use the per-satellite model on the economics page, times the fleet. Launch time assumes Starship flights at the rate you set."),
    "fin": ("Fin temperature map", "Steady state in sunlight. Colour spans the temperatures on the plate. Read the scale under the map, and compare settings by the numbers above it."),
    "bom": ("Parts list", "Select an item for its supplier, process and notes."),
}
VIEWERS = {
    "viewer-reference": ("CS-200, to scale", "Solar wings in orange, radiator wings in pale blue. The radiator's faces are parallel to the Sun's rays, so in the Sun's view it becomes a line.", "reference.png",
                         "CS-200 reference satellite: two solar wings left and right, two radiator wings up and down."),
    "viewer-pathfinder": ("CS-P16", "Slide from stowed to deployed to exploded. On a phone, drag sideways to turn the model.", "pathfinder_deployed.png",
                          "CS-P16 pathfinder with solar wings out and the radiator fin deployed as a tail."),
}


def widget_html(name):
    if name in VIEWERS:
        t, cap, img, alt = VIEWERS[name]
        return ('<figure class="fig viewer" data-widget="%s"><h3>%s</h3><div class="stage"><img src="figures/%s" alt="%s" width="1071" height="837"></div>'
                '<div class="ctls"></div><div class="out" aria-live="polite">Drag to turn the model. Tap a part to name it.</div><figcaption>%s</figcaption></figure>') % (name, t, img, html.escape(alt), cap)
    t, cap = WIDGETS[name]
    return ('<figure class="fig" data-widget="%s"><h3>%s</h3><div class="ctls"></div><div class="out" aria-live="polite"></div><div class="chart"></div>'
            '<figcaption>%s</figcaption></figure>') % (name, t, cap)


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", html.unescape(re.sub(r"<[^>]+>", "", text)).lower()).strip("-")[:40].strip("-")


def sources_html(D):
    out = ["<ol class='src'>"]
    for s in D["sources"]:
        n = D["src_index"][s["id"]]
        title = '<a href="%s">%s</a>' % (html.escape(s["url"]), html.escape(s["title"])) if s["url"] else html.escape(s["title"])
        out.append('<li id="sources-s%d">%s. %s. <span>%s</span></li>' % (n, title, html.escape(s["publisher"]), html.escape(s["used"])))
    return "".join(out) + "</ol>"


def page_html(i, D):
    sl, name, label, _ = K.PAGES[i]
    text = K.fill(open(os.path.join(ROOT, "docs", "src", name)).read(), D)
    title = re.search(r"^# (.+)$", text, re.M).group(1)
    lede = " ".join(l[2:] for l in text.splitlines() if l.startswith("> "))
    body = "\n".join(l for l in text.splitlines() if not l.startswith("# ") and not l.startswith("> ") and not l.startswith("!["))
    body = re.sub(r"\(page:([a-z]+)\)", r"(#\1)", body)
    body = re.sub(r"\s*\[@([a-z0-9-]+)\]", lambda mm: '<a class="cite" href="#sources-s%d" aria-label="Source %d">%d</a>' % ((D["src_index"][mm.group(1)],) * 3), body)
    slots = {}

    def hold(kind):
        def f(mm):
            key = "SLOT%dX" % len(slots)
            slots[key] = (kind, mm.group(1))
            return "\n\n" + key + "\n\n"
        return f
    body = re.sub(r"<!-- table:([a-z-]+) -->", hold("t"), body)
    body = re.sub(r"<!-- widget:([a-z-]+) -->", hold("w"), body)
    body = re.sub(r"<!-- (sources) -->", hold("s"), body)
    out = markdown.markdown(body, extensions=["tables", "fenced_code", "sane_lists"])
    for key, (kind, val) in slots.items():
        rep = K.html_table(D["tables"][val]) if kind == "t" else widget_html(val) if kind == "w" else sources_html(D)
        out = out.replace("<p>%s</p>" % key, rep)
    out = out.replace("<table>", "<div class='tw'><table>").replace("</table>", "</table></div>").replace("<div class='tw'><div class='tw'>", "<div class='tw'>").replace("</table></div></div>", "</table></div>")
    out = re.sub(r' style="text-align: right;"', " class='n'", out)
    heads = []

    def h2(mm):
        hid = "%s-%s" % (sl, slug(mm.group(1)))
        heads.append((hid, mm.group(1)))
        return '<h2 id="%s">%s</h2>' % (hid, mm.group(1))
    out = re.sub(r"<h2>(.*?)</h2>", h2, out)
    onpage = "<ul class='onpage'>%s</ul>" % "".join('<li><a href="#%s">%s</a></li>' % h for h in heads)
    prev = K.PAGES[i - 1] if i else ("home", "", "Overview", "")
    nxt = K.PAGES[i + 1] if i + 1 < len(K.PAGES) else None
    pager = '<nav class="pager" aria-label="Chapters"><a href="#%s"><small>Previous</small>%s</a>%s</nav>' % (
        prev[0], prev[2], '<a href="#%s"><small>Next</small>%s</a>' % (nxt[0], nxt[2]) if nxt else "")
    sec = ('<section class="page" id="%s" data-title="%s"><p class="eyebrow">%02d · %s</p><h1>%s</h1><p class="lede">%s</p>%s%s%s</section>'
           % (sl, label, i + 1, label, title, lede, onpage, out, pager))
    return sec, heads


def home_html(D, heads):
    F = D["F"]
    stats = [(F["gw_n"], "CS-200 satellites make one gigawatt of AI compute, the scale of a Colossus-class site"),
             ("%s m²" % F["area"], "of radiator per satellite, %s%% of its solar array. %s m² if the chips take hotter coolant" % (F["area_ratio_pct"], F["hot_area"])),
             ("%s–%s" % (F["gw_fl_lo"], F["gw_fl_hi"]), "Starship flights to launch that gigawatt"),
             ("$%s/kg" % F["L_be"], "launch price at which the fleet matches the ground. Today it is $600 to $900")]
    paths = [("economics", "04", "The gigawatt case", "A fleet in orbit against a data center on the ground: cost, launches, production."),
             ("physics", "01", "Why the radiator is small", "How heat leaves a spacecraft, then every watt of the heat budget."),
             ("proof", "07", "How it gets proven", "Four steps from one radiator panel in a vacuum chamber to production.")]
    smap = "".join('<li><a href="#%s"><b>%s</b></a><span>%s</span><span>%s</span></li>' % (
        sl, label, desc, " · ".join('<a href="#%s">%s</a>' % h for h in heads[sl])) for sl, _, label, desc in K.PAGES)
    return """<section class="page hero" id="home" data-title="Overview">
<p class="eyebrow">Cold Sky · a research project on data centers in orbit · revision %s</p>
<h1>A gigawatt in orbit doesn't need <em>giant radiators</em>.</h1>
<p class="lede">Chips cooled by 45 °C liquid shed their heat through a radiator one-third the size of the solar array that powers them. This site sizes a production compute satellite, scales it to a gigawatt, and sets the bill against a data center on the ground.</p>
<figure class="hero-fig" data-widget="hero"><svg viewBox="-50 -46 135 95" role="img" aria-label="The reference satellite drawn to scale in two views. Seen from the Sun, the solar array is a wide bar and the radiator is a thin line. Seen from the side, the radiator shows its two wings of 27.5 by 6 metres."></svg>
<div class="out" aria-live="polite"></div><div class="ctls"></div></figure>
<div class="stats">%s</div>
<h2 id="home-ways">Three ways in</h2>
<div class="paths">%s</div>
<h2 id="home-map">Everything on this site</h2>
<ul class="map">%s</ul>
<p class="status"><b>Status.</b> Concept design, revision %s. Nothing here is flight-qualified. The models agree with each other and with published figures. Only tests check them against hardware. <a href="#open">See what is still open.</a></p>
</section>""" % (F["rev"], "".join("<div><b>%s</b><span>%s</span></div>" % s for s in stats),
                 "".join('<a href="#%s"><i>%s</i><b>%s</b><span>%s</span></a>' % p for p in paths), smap, F["rev"])


def site_data(D):
    m = json.loads(json.dumps(D["m"]))
    cad = m.pop("cad")
    m["ref"]["orbit"].pop("year", None)
    m["forward"].pop("curves", None)
    m["econ"].pop("grid", None)
    for c in m["pf"]["thermal"]["modes"].values():
        for case in c["cases"].values():
            case.pop("T", None)
    for man in cad.values():
        man["parts"] = {k: 1 for k in man["parts"]}
    return {"m": m, "F": D["F"], "cad": cad}


def build():
    D = K.load()
    pages, heads = [], {}
    for i in range(len(K.PAGES)):
        sec, hs = page_html(i, D)
        pages.append(sec)
        heads[K.PAGES[i][0]] = hs
    toc = '<li><a href="#home"><b>Overview</b><span>The claim, in one picture.</span></a></li>' + "".join(
        '<li><a href="#%s"><b>%s</b><span>%s</span></a></li>' % (sl, label, desc) for sl, _, label, desc in K.PAGES)
    js = "\n".join(open(os.path.join(HERE, "src", f)).read() for f in ("model.js", "charts.js", "viewer.js", "app.js"))
    data = json.dumps(site_data(D), separators=(",", ":")).replace("</", "<\\/")
    faces = [("Big Shoulders Display", 600, "big-shoulders-display-latin-600"), ("Big Shoulders Display", 800, "big-shoulders-display-latin-800"),
             ("Atkinson Hyperlegible Next", 400, "atkinson-hyperlegible-next-latin-400"), ("Atkinson Hyperlegible Next", 600, "atkinson-hyperlegible-next-latin-600"),
             ("Atkinson Hyperlegible Next", 700, "atkinson-hyperlegible-next-latin-700"), ("Atkinson Hyperlegible Mono", 400, "atkinson-hyperlegible-mono-latin-400"),
             ("Atkinson Hyperlegible Mono", 600, "atkinson-hyperlegible-mono-latin-600")]
    fonts = "<style>\n%s\n</style>" % "\n".join('@font-face{font-family:"%s";font-weight:%d;font-display:swap;src:url(vendor/fonts/%s-normal.woff2) format("woff2")}' % f for f in faces)
    meta = ('<link rel="canonical" href="{u}">\n<meta name="author" content="Xavier Torgerson">\n<meta property="og:type" content="website">\n'
            '<meta property="og:site_name" content="Xavier Torgerson">\n<meta property="og:url" content="{u}">\n<meta property="og:title" content="{t}">\n'
            '<meta property="og:description" content="{d}">\n<meta property="og:image" content="{u}og.png">\n<meta property="og:image:width" content="1200">\n'
            '<meta property="og:image:height" content="630">\n<meta name="twitter:card" content="summary_large_image">').format(u=URL, t=TITLE, d=html.escape(DESC))
    doc = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
%s
<link rel="icon" href="data:,">
%s
<style>
%s
</style>
</head>
<body>
<style>
%s
</style>
<header class="bar"><a class="mark" href="#home">COLD SKY</a><span class="where" id="where">Overview</span><button class="menu" type="button" aria-expanded="false" aria-controls="toc">Contents</button></header>
<div class="shell">
<nav class="toc" id="toc" aria-label="Contents"><ol>%s</ol><p class="rev">Revision %s · 4 December 2026<br>Concept design, not flight-qualified</p></nav>
<main>
<style>
%s
</style>
<style>
%s
</style>
%s
<style>
%s
</style>
%s
</main>
</div>
<footer class="credit">Cold Sky, a research project on data centers in orbit, by <a href="https://xlt.pw">Xavier Torgerson</a>. <a href="https://github.com/xaviertorgerson/cold-sky">Source</a></footer>
<script type="application/json" id="data">%s</script>
<script src="%s"></script>
<script>
%s
</script>
</body>
</html>
""" % (TITLE, html.escape(DESC), meta, fonts, HEAD_CSS, SHELL_CSS, toc, D["F"]["rev"], PROSE_CSS, HOME_CSS, home_html(D, heads), FIG_CSS, "\n".join(pages), data, THREE, js)
    with open(os.path.join(HERE, "index.html"), "w") as f:
        f.write(doc)
    import numpy as np
    shutil.rmtree(os.path.join(HERE, "meshes"), ignore_errors=True)
    os.makedirs(os.path.join(HERE, "meshes"))
    for model in ("pathfinder", "reference"):          # STL exports -> one indexed JSON mesh file per model
        meshes, digits = {}, 2 if model == "pathfinder" else 4
        for part in D["m"]["cad"][model]["parts"]:
            raw = np.frombuffer(open(os.path.join(ROOT, "cad", "exports", model, part + ".stl"), "rb").read()[84:],
                                dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
            pts = np.round(raw["v"].reshape(-1, 3).astype(np.float64), digits)
            uniq, inv = np.unique(pts, axis=0, return_inverse=True)
            meshes[part] = {"v": [float(x) for x in uniq.flatten()], "i": [int(x) for x in np.asarray(inv).flatten()]}
        with open(os.path.join(HERE, "meshes", model + ".json"), "w") as f:
            json.dump(meshes, f, separators=(",", ":"))
    os.makedirs(os.path.join(HERE, "figures"), exist_ok=True)
    for fn in ("reference.png", "pathfinder_deployed.png"):
        shutil.copy(os.path.join(ROOT, "docs", "figures", fn), os.path.join(HERE, "figures"))
    print("site/index.html %d KB, data %d KB, %d pages" % (len(doc) // 1024, len(data) // 1024, len(pages) + 1))


if __name__ == "__main__":
    build()
