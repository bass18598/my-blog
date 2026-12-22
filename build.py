"""Turns posts/*.md into a website inside site/."""
import html, os, pathlib
import markdown

NAME = "Interval"
ADS = os.getenv("ADSENSE_ID", "")  # looks like ca-pub-XXXXXXXXXXXXXXXX
ad_tag = (f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADS}" '
          'crossorigin="anonymous"></script>') if ADS else ""

def page(title, body):
    return (f'<!doctype html><html lang="en"><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title>'
            '<style>body{max-width:42rem;margin:auto;padding:1rem;font:1.1rem/1.7 system-ui}a{color:#c4155f}</style>'
            f'{ad_tag}<h1><a href="index.html">{NAME}</a></h1>{body}'
            '<footer><hr><a href="privacy.html">Privacy policy</a></footer></html>')

out = pathlib.Path("site"); out.mkdir(exist_ok=True)
links = []
for f in sorted(pathlib.Path("posts").glob("*.md"), reverse=True):
    text = f.read_text(encoding="utf-8")
    title = text.splitlines()[0].lstrip("# ")
    (out / f"{f.stem}.html").write_text(page(title, markdown.markdown(text)), encoding="utf-8")
    links.append(f'<li><a href="{f.stem}.html">{html.escape(title)}</a></li>')
(out / "index.html").write_text(page(NAME, "<ul>" + "".join(links) + "</ul>"), encoding="utf-8")
privacy = pathlib.Path("privacy.md").read_text(encoding="utf-8")
(out / "privacy.html").write_text(page("Privacy policy", markdown.markdown(privacy)), encoding="utf-8")
if ADS:
    (out / "ads.txt").write_text(f"google.com, {ADS.removeprefix('ca-')}, DIRECT, f08c47fec0942fa0\n")
