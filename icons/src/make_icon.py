# Builds icon.svg from src/arm.png (the coach's photo) with blood running down the bicep.
# Coordinates below are in the photo's own pixels (432 x 514).
import base64, math, random
random.seed(7)
img = base64.b64encode(open('src/arm.png', 'rb').read()).decode()
S = 1.08; OX = -25; OY = -22

def spline(pts, n=40):
    P = [pts[0]] + pts + [pts[-1]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i-1], P[i], P[i+1], P[i+2]
        for k in range(n):
            t = k / n; t2, t3 = t*t, t*t*t
            out.append(tuple(0.5*((2*p1[j]) + (-p0[j]+p2[j])*t + (2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t2 + (-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t3) for j in (0, 1)))
    out.append(pts[-1]); return out

def stream(pts, wmin, wmax, seed):
    s = spline(pts); L, R = [], []
    for i, (x, y) in enumerate(s):
        t = i / (len(s) - 1)
        a, b = s[max(0, i-1)], s[min(len(s)-1, i+1)]
        dx, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dy) or 1
        nx, ny = -dy/l, dx/l
        w = (wmin + (wmax - wmin) * t**2.2 + 0.9*math.sin(t*17 + seed)) / 2
        wl = w * (1 + 0.15*math.sin(t*11 + seed*2)); wr = w * (1 + 0.15*math.cos(t*9 + seed))
        L.append((x + nx*wl, y + ny*wl)); R.append((x - nx*wr, y - ny*wr))
    ex, ey = s[-1]; r = wmax * 0.62
    d = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in L)
    d += ' L' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in reversed(R)) + ' Z'
    hi = 'M' + ' L'.join(f'{x - (x-lx)*0.55:.1f} {y - (y-ly)*0.55:.1f}' for (x, y), (lx, ly) in list(zip(s, L))[5:-6])
    return d, hi, (ex, ey + r*0.3), r

streams = [
    ([(146, 296), (142, 318), (144, 336)], 6, 10, 1),
    ([(163, 300), (159, 340), (163, 388), (158, 448)], 7, 15, 2),
    ([(184, 302), (189, 352), (185, 418), (190, 474)], 9, 19, 3),
    ([(204, 300), (209, 330), (207, 362)], 6, 12, 4),
    ([(223, 300), (232, 340), (230, 402)], 7, 14, 5),
    ([(240, 296), (246, 316)], 5, 9, 6),
]
body = hi = sh = ''
for pts, a, b, sd in streams:
    d, h, (ex, ey), r = stream(pts, a, b, sd)
    bulb = f'<ellipse cx="{ex:.1f}" cy="{ey-r*0.1:.1f}" rx="{r:.1f}" ry="{r*1.2:.1f}"/>'
    body += f'<path d="{d}"/>' + bulb; sh += f'<path d="{d}"/>' + bulb
    hi += f'<path d="{h}"/><ellipse cx="{ex - r*0.35:.1f}" cy="{ey - r*0.45:.1f}" rx="{r*0.22:.1f}" ry="{r*0.32:.1f}"/>'

wound = "M128 300 C122 266 150 238 192 236 C234 234 262 262 254 296 C250 302 245 304 239 301 C233 307 227 309 221 305 C213 311 205 310 199 305 C191 313 181 312 173 306 C165 310 157 309 151 303 C143 305 132 306 128 300 Z"
spl = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in [(128,282,2.2),(124,293,1.4),(254,281,1.8),(259,290,1.2),(176,266,1.5),(210,264,1.1),(232,268,1.6)])

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 512 512" width="512" height="512">
<defs>
  <radialGradient id="bg" cx=".5" cy=".5" r=".75"><stop offset="0" stop-color="#3b1216"/><stop offset="1" stop-color="#080405"/></radialGradient>
  <linearGradient id="bl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6e0009"/><stop offset=".5" stop-color="#9a0c16"/><stop offset="1" stop-color="#7c040d"/></linearGradient>
  <filter id="cut" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  -12 -12 -12 0 33.6"/></filter>
  <filter id="white" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  -12 -12 -12 0 33.6"/></filter>
  <mask id="arm" maskUnits="userSpaceOnUse" x="0" y="0" width="432" height="514"><image width="432" height="514" href="data:image/png;base64,{img}" xlink:href="data:image/png;base64,{img}" filter="url(#white)"/></mask>
  <filter id="blur3"><feGaussianBlur stdDeviation="3"/></filter>
  <filter id="blur1"><feGaussianBlur stdDeviation=".8"/></filter>
</defs>
<rect width="512" height="512" fill="url(#bg)"/>
<g transform="translate({OX:.2f} {OY}) scale({S:.5f})">
  <image width="432" height="514" href="data:image/png;base64,{img}" xlink:href="data:image/png;base64,{img}" filter="url(#cut)"/>
  <g mask="url(#arm)">
  <g fill="#5a0007" opacity=".45" filter="url(#blur3)" transform="translate(1.5 2.5)">{sh}</g>
  <path d="{wound}" fill="#7a0610" opacity=".5" filter="url(#blur3)" transform="translate(0 4)"/>
  <g fill="url(#bl)" opacity=".94">{body}<path d="{wound}"/>{spl}</g>
  <path d="M160 283 C170 280 178 281 188 279 C198 277 208 279 220 280 C210 283 200 284 190 284 C180 285 170 285 160 283 Z" fill="#220002"/><path d="M162 283 L181 279 L198 278 L216 280" fill="none" stroke="#5c0009" stroke-width="2" filter="url(#blur1)"/>
  <g fill="none" stroke="#ff9d9d" stroke-width="1.4" stroke-linecap="round" opacity=".55" filter="url(#blur1)">{hi.replace('<ellipse', '<ellipse fill="#ffc4c4" stroke="none"')}</g>
  <path d="M140 280 C160 266 206 262 244 276" fill="none" stroke="#ffb0b0" stroke-width="3" opacity=".45" filter="url(#blur1)"/>
  </g>
  <g fill="url(#bl)">
    <path d="M190 490 c5 8 8 13 4 17 c-4 4 -11 1 -10 -6 c1 -4 3 -7 6 -11 z"/>
    <path d="M158 462 c4 6 6 10 3 13 c-3 3 -8 1 -7 -4 c1 -3 2 -6 4 -9 z"/>
  </g>
</g>
</svg>'''
open('icon.svg', 'w').write(svg)
