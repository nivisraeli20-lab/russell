"""Build the Claude-artifact preview copy of a landing page.

The artifact viewer blocks self-hosted font files, so the preview loads the same
fonts from Google Fonts instead. The live site (Netlify) keeps self-hosted fonts.
Usage: python3 build-preview.py <site-dir> <preview-dir>
"""
import re, shutil, sys, pathlib

site, out = map(pathlib.Path, sys.argv[1:3])
if out.exists():
    shutil.rmtree(out)
shutil.copytree(site, out, ignore=shutil.ignore_patterns('fonts'))

html = (out / 'index.html').read_text()
html = re.sub(r'@font-face\{[^\n]*\}\n', '', html)                      # drop self-hosted faces
html = re.sub(r'<link rel="preload" href="fonts/[^>]*>\n', '', html)      # drop font preloads
google = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
          '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
          '<link href="https://fonts.googleapis.com/css2?family=Heebo:wght@400;500;600;700;800'
          '&family=Suez+One&display=swap" rel="stylesheet">\n<style>')
html = html.replace('<style>', google, 1)
html = html.replace('--hfont:Suez;', "--hfont:'Suez One';")
(out / 'index.html').write_text(html)
print('preview built at', out)
