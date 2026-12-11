"""Personajes originales de la portada y marcas de la gráfica de cien."""
from math import sin

# Each silhouette is drawn inside a 100 × 100 unit square.
SHAPES = [
    "M10 71C11 51 24 42 28 25C32 8 44 4 56 9C70 15 65 36 78 45C92 56 100 74 90 86C79 98 60 89 45 92C27 96 5 92 10 71Z",
    "M6 66C5 48 18 42 23 24C29 4 52 7 58 24C65 42 74 23 87 31C102 40 89 61 91 75C94 95 75 96 58 89C45 83 39 94 24 91C12 89 7 80 6 66Z",
    "M6 72C4 54 14 45 28 40C39 36 30 21 42 12C55 2 68 15 68 28C69 41 82 38 89 48C101 64 95 87 78 91C67 93 55 86 44 91C26 99 8 93 6 72Z",
    "M8 73C10 54 9 33 23 19C37 6 54 7 68 18C86 32 78 47 88 63C98 80 90 93 72 92C57 91 50 86 38 91C23 97 6 90 8 73Z",
    "M9 65C14 47 29 44 34 30C41 10 50 5 62 9C76 15 67 34 77 44C88 54 96 61 92 77C90 94 72 91 60 89C46 87 38 97 23 92C12 89 6 78 9 65Z",
    "M7 71C3 55 16 44 29 41C40 36 42 13 58 12C75 11 73 34 80 46C84 54 92 54 95 67C100 84 89 94 72 91C56 88 52 82 40 88C25 95 11 89 7 71Z",
]
COLORS = ['#9DA78B','#D8C8D4','#E8D59D','#AABCB4','#28535B','#B5AD8E','#DDD8C7']
INK = '#283A36'

def face(i, dark=False):
    ink = '#F4EEDC' if dark else INK
    return (f'<g fill="{ink}"><ellipse cx="43" cy="51" rx="1.65" ry="2.65"/>'
            f'<ellipse cx="56" cy="50" rx="1.65" ry="2.65"/></g>'
            f'<path d="{["M46 57q4 4 8-1","M47 58q3-2 6 0","M47 57q4 2 7-1"][i%3]}" fill="none" stroke="{ink}" stroke-width="1.3" stroke-linecap="round"/>')

def character(i,color):
    legs = '<path d="M34 88q0 10-4 15l-7 1m43-16q0 9 4 14l7 1" fill="none" stroke="#39453D" stroke-width="2" stroke-linecap="round"/>'
    return legs+f'<path d="{SHAPES[i%len(SHAPES)]}" fill="{color}" stroke="#38443C" stroke-width="1.0" stroke-linejoin="round"/>'+face(i,color==COLORS[4])

def cover():
    # Back-to-front placement preserves the silhouettes as one illustrated crowd.
    cast=[(5,5,174,63,1.16,-10),(3,0,265,54,1.38,8),(0,2,110,135,1.34,-7),
          (2,1,298,141,1.28,9),(1,3,193,155,1.22,0),(3,6,62,220,1.22,-12),
          (4,4,147,205,1.58,-4),(5,2,264,249,1.15,5),(2,0,347,248,.9,10)]
    group=''.join(f'<g transform="translate({x} {y}) rotate({rot} 50 85) scale({scale})">{character(i,COLORS[c])}</g>' for i,c,x,y,scale,rot in cast)
    return f'''<svg class="cover-art" viewBox="44 12 421 389" preserveAspectRatio="xMidYMid meet" aria-hidden="true">
    <defs><pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse"><path d="M-1 5l6-6m-3 9 6-6" fill="none" stroke="#a7a28e" stroke-width=".6"/></pattern></defs>
    <path d="M62 282C50 207 87 99 165 61S342 38 394 105s47 153 7 211c-28 40-89 57-167 58-75 2-156-12-172-92Z" fill="#ebe9dc"/>
    <ellipse cx="253" cy="361" rx="163" ry="12" fill="url(#hatch)" opacity=".65"/>
    <g stroke="#758174" stroke-width="1.5" fill="none" stroke-linecap="round"><path d="m111 119-7-8m17 2-1-10m-16 27-10-3m304 79 8-7m-7 15 12-1M88 300l-9-4m15-2-3-9"/>
    <path d="M330 42q8-7 15 0q-8-1-15 0Zm-204 3q5-4 11 0m-9 7q6-5 14-2"/></g>{group}</svg>'''

def crowd():
    defs=''.join(f'<symbol id="unit-{i}" viewBox="0 0 100 106"><path d="{s}" fill="currentColor" stroke="var(--edge)" stroke-width="2"/>{face(i)}</symbol>' for i,s in enumerate(SHAPES))
    units=''.join(f'<use href="#unit-{(i*7+i//10)%6}" class="unit{" counted" if i<15 else ""}" x="{(i%10)*32+1}" y="{(i//10)*27}" width="31" height="30"/>' for i in range(100))
    return '<svg viewBox="0 0 322 276" aria-hidden="true" class="crowd"><defs>'+defs+'</defs>'+units+'</svg>'
