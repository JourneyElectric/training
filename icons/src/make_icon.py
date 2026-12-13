# Generates icon.svg: a shaded, veiny flexed bicep with blood running down it.
def drip(x, y, L, w):
    r = w / 2
    return f'<path d="M{x} {y} L{x} {y+L} a{r} {r+3} 0 1 0 {w} 0 L{x+w} {y} Z"/>'

B = "M92 340 C96 222 168 116 266 108 C360 100 404 192 394 300 C390 342 372 364 350 376 L110 380 Z"
drips = [(150,138,95,22),(232,112,205,30),(300,114,115,22),(352,130,62,16)]
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
<defs>
  <radialGradient id="bg" cx=".5" cy=".42" r=".75"><stop offset="0" stop-color="#3a1519"/><stop offset="1" stop-color="#0b0608"/></radialGradient>
  <radialGradient id="bi" cx=".36" cy=".26" r=".8"><stop offset="0" stop-color="#ffe1c6"/><stop offset=".35" stop-color="#f3b48b"/><stop offset=".75" stop-color="#cd7b52"/><stop offset="1" stop-color="#9d5232"/></radialGradient>
  <radialGradient id="de" cx=".45" cy=".3" r=".85"><stop offset="0" stop-color="#f7c39c"/><stop offset=".6" stop-color="#d58a60"/><stop offset="1" stop-color="#94492b"/></radialGradient>
  <linearGradient id="ua" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e7a079"/><stop offset=".5" stop-color="#c97a52"/><stop offset="1" stop-color="#8a4327"/></linearGradient>
  <linearGradient id="fa" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#a95d3b"/><stop offset=".45" stop-color="#f1b38a"/><stop offset=".8" stop-color="#d08259"/><stop offset="1" stop-color="#9a5234"/></linearGradient>
  <linearGradient id="fi" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f6c29b"/><stop offset=".6" stop-color="#d88d63"/><stop offset="1" stop-color="#a65b39"/></linearGradient>
  <linearGradient id="bl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c3101a"/><stop offset="1" stop-color="#7a040a"/></linearGradient>
  <filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>
  <filter id="soft2" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2.5"/></filter>
  <clipPath id="cb"><path d="{B}"/></clipPath>
  <clipPath id="cf"><path d="M338 404 C344 330 362 262 378 190 L470 174 C482 240 482 330 466 420 C456 462 400 472 360 452 Z"/></clipPath>
</defs>
<rect width="512" height="512" fill="url(#bg)"/>
<g stroke="#2a140c" stroke-width="6" stroke-linejoin="round">
  <!-- forearm -->
  <path d="M338 404 C344 330 362 262 378 190 L470 174 C482 240 482 330 466 420 C456 462 400 472 360 452 Z" fill="url(#fa)"/>
  <!-- fist -->
  <path d="M362 122 C360 86 386 64 416 62 L470 60 C496 60 506 86 500 116 L492 166 C488 186 470 194 448 190 L392 180 C372 176 362 160 362 140 Z" fill="url(#fi)"/>
  <!-- upper arm underside -->
  <path d="M0 300 C40 282 90 286 122 300 L362 330 C432 336 472 382 456 432 C446 470 402 482 362 478 L80 490 C40 492 0 474 0 474 Z" fill="url(#ua)"/>
  <!-- biceps -->
  <path d="{B}" fill="url(#bi)" stroke="none"/>
</g>
<!-- forearm detail -->
<g clip-path="url(#cf)">
  <path d="M352 420 C360 340 380 280 398 196" stroke="#7d3c22" stroke-width="10" fill="none" opacity=".45" filter="url(#soft)"/>
  <ellipse cx="372" cy="345" rx="40" ry="70" fill="#5e2a16" opacity=".55" filter="url(#soft)"/>
</g>
<!-- fist detail -->
<g fill="none" stroke="#5a2a17" stroke-linecap="round">
  <path d="M374 98 C402 106 446 106 492 98" stroke-width="4" opacity=".7"/>
  <path d="M370 130 C400 138 446 138 494 130" stroke-width="4" opacity=".7"/>
  <path d="M378 158 C410 148 452 150 482 168" stroke-width="5" opacity=".8"/>
  <path d="M392 64 C394 80 392 92 386 104 M428 62 C430 78 428 92 424 104 M464 61 C466 78 464 92 460 104" stroke-width="3" opacity=".5"/>
  <path d="M378 80 C390 70 404 66 420 66" stroke="#ffe0c8" stroke-width="5" opacity=".6"/>
</g>
<!-- biceps shading and definition -->
<g clip-path="url(#cb)">
  <path d="M120 372 C200 340 300 342 392 330" stroke="#6e3119" stroke-width="22" fill="none" opacity=".55" filter="url(#soft)"/>
  <path d="M206 150 C246 214 262 264 252 340" stroke="#8a4528" stroke-width="10" fill="none" opacity=".35" filter="url(#soft)"/>
  <ellipse cx="380" cy="300" rx="30" ry="80" fill="#5e2a16" opacity=".5" filter="url(#soft)"/>
  <ellipse cx="200" cy="175" rx="74" ry="36" fill="#fff1e4" opacity=".6" transform="rotate(-32 196 168)" filter="url(#soft)"/>
  <!-- veins: shadow, body, highlight -->
  <g fill="none" stroke-linecap="round" stroke-linejoin="round">
    <g stroke="#4a1e0e" stroke-width="16" opacity=".45" transform="translate(4 5)" filter="url(#soft2)">
      <path id="v1" d="M120 352 C168 322 190 304 226 302 C262 300 282 270 302 250 C322 230 338 204 348 168"/>
      <path d="M226 302 C236 262 232 232 252 198"/>
      <path d="M302 250 C326 262 346 270 376 266"/>
      <path d="M170 322 C168 290 180 270 176 240"/>
    </g>
    <g stroke="#a9593a" stroke-width="13">
      <path d="M120 352 C168 322 190 304 226 302 C262 300 282 270 302 250 C322 230 338 204 348 168"/>
      <path d="M226 302 C236 262 232 232 252 198"/>
      <path d="M302 250 C326 262 346 270 376 266"/>
      <path d="M170 322 C168 290 180 270 176 240"/>
    </g>
    <g stroke="#ffd6b8" stroke-width="5" opacity=".75" transform="translate(-3 -3.5)" filter="url(#soft2)">
      <path d="M120 352 C168 322 190 304 226 302 C262 300 282 270 302 250 C322 230 338 204 348 168"/>
      <path d="M226 302 C236 262 232 232 252 198"/>
      <path d="M302 250 C326 262 346 270 376 266"/>
      <path d="M170 322 C168 290 180 270 176 240"/>
    </g>
  </g>
  <!-- blood -->
  <g fill="url(#bl)">
    <path d="M40 0 H470 V118 C430 128 400 108 362 120 C322 134 300 100 262 108 C226 116 204 112 174 130 C148 146 116 140 80 156 L40 160 Z"/>
    {''.join(drip(*d) for d in drips)}
  </g>
  <g fill="#ff8a8f" opacity=".7">
    <path d="M157 146 h5 v80 a2.5 2.5 0 0 1 -5 0 Z"/><path d="M240 124 h6 v185 a3 3 0 0 1 -6 0 Z"/><path d="M307 124 h5 v95 a2.5 2.5 0 0 1 -5 0 Z"/>
  </g>
</g>
<!-- biceps outline (top only) -->
<path d="M94 352 C96 222 168 116 266 108 C360 100 404 192 396 300" fill="none" stroke="#2a140c" stroke-width="6" stroke-linecap="round"/>
<!-- deltoid -->
<path d="M0 262 C48 236 118 252 128 326 C134 384 106 440 56 470 L0 482 Z" fill="url(#de)" stroke="#2a140c" stroke-width="6" stroke-linejoin="round"/>
<path d="M24 316 C60 316 86 342 94 386" stroke="#7a3a20" stroke-width="12" fill="none" opacity=".35" filter="url(#soft)"/>
<ellipse cx="50" cy="284" rx="38" ry="15" fill="#ffe6d2" opacity=".45" transform="rotate(-15 60 262)" filter="url(#soft)"/>
<!-- falling drops -->
<g fill="url(#bl)" stroke="#2a140c" stroke-width="4">
  <path d="M250 486 c9 13 13 20 6 27 c-7 7 -18 1 -16 -10 c2 -6 5 -11 10 -17 z"/>
  <path d="M168 480 c7 10 10 16 5 21 c-6 6 -14 1 -12 -8 c1 -5 4 -9 7 -13 z"/>
</g>
</svg>'''
open('icon.svg', 'w').write(svg)
