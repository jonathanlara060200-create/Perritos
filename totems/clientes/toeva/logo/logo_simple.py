"""Logo simplificado de Toeva & More para imprimir: solo la niña + TOEVA AND MORE.
Se quitan estrellas, destellos, corazoncitos, ositos, plumones, termo, mancha rosa y el texto chiquito.
Colores = filamentos: negro, blanco, beige (piel), rosa bajito (suéter/mejillas)."""
import pathlib
D = pathlib.Path(__file__).parent; F = D.parents[2] / "vendor" / "fonts"
NEG, BLA, PIEL, ROSA, ROSA2 = "#2B2B2B", "#FFFFFF", "#F3D9C6", "#F6B7C9", "#E98FAE"
corazon = lambda x, y, s, c: (f'<path transform="translate({x} {y}) scale({s})" fill="{c}" '
                              'd="M0 3 C-6 -2 -4 -8 0 -5 C4 -8 6 -2 0 3Z"/>')
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="-60 -54 120 122" width="480" height="488">
<style>@font-face{{font-family:Fredoka;src:url("file://{F}/Fredoka-700.ttf")}}
text{{font-family:Fredoka;font-weight:700;text-anchor:middle;fill:{NEG}}}</style>
<!-- pelo atrás -->
<path fill="{NEG}" d="M-27 -22 C-30 -52 30 -52 27 -22 L29 8 C20 12 -20 12 -29 8Z"/>
<!-- suéter -->
<path fill="{ROSA}" stroke="{NEG}" stroke-width="1.6" d="M-24 22 C-24 8 -14 2 0 2 C14 2 24 8 24 22 L24 30 L-24 30Z"/>
<path fill="none" stroke="{NEG}" stroke-width="1.2" d="M-9 3.5 C-5 7 5 7 9 3.5"/>
<!-- cara -->
<ellipse cx="0" cy="-16" rx="21" ry="18.5" fill="{PIEL}" stroke="{NEG}" stroke-width="1.6"/>
<!-- fleco -->
<path fill="{NEG}" d="M-22 -14 C-25 -42 25 -42 22 -14 C19 -19 16 -21 13 -21 C10 -24 5 -24 3 -22 C-1 -25 -7 -24 -9 -21 C-13 -23 -18 -20 -22 -14Z"/>
<!-- ojos, mejillas y sonrisa -->
<ellipse cx="-8" cy="-13" rx="3" ry="3.6" fill="{NEG}"/><ellipse cx="8" cy="-13" rx="3" ry="3.6" fill="{NEG}"/>
<circle cx="-7" cy="-14.4" r="1.1" fill="{BLA}"/><circle cx="9" cy="-14.4" r="1.1" fill="{BLA}"/>
<ellipse cx="-13.5" cy="-6" rx="3.6" ry="2.3" fill="{ROSA2}"/><ellipse cx="13.5" cy="-6" rx="3.6" ry="2.3" fill="{ROSA2}"/>
<path fill="none" stroke="{NEG}" stroke-width="1.3" stroke-linecap="round" d="M-3 -6 C-1.5 -3.5 1.5 -3.5 3 -6"/>
{corazon(15, -30, 0.75, ROSA2)}
<!-- letras -->
<text x="0" y="51" font-size="21" letter-spacing="1">TOEVA</text>
{corazon(-14.8, 44.6, 0.62, ROSA2)}
<text x="0" y="63" font-size="10.5" letter-spacing="0.6">AND MORE</text>
</svg>'''
(D / "logo_simple.svg").write_text(svg)
(D / "logo_simple.html").write_text(f'<html><body style="margin:0;background:#fff">{svg}</body></html>')
print("ok")
