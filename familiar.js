/* The story has a single guide. Keep the outline and seal from art/guide.svg,
   with heavier strokes for the small space beside the speech balloon. */
(() => {
  'use strict';

  const hand = path => `<g class="fam-hand" fill="none">
    <path d="${path}" stroke="#ffe489" stroke-width="18"/>
    <path d="${path}" stroke="#321d0d" stroke-width="9"/>
  </g>`;

  const icon = `<svg class="familiar" viewBox="0 0 320 320" aria-hidden="true"
      focusable="false" stroke-linecap="round" stroke-linejoin="round">
    <defs>
      <radialGradient id="fam-halo">
        <stop stop-color="#ffb320" stop-opacity=".62"/>
        <stop offset="1" stop-color="#ffa417" stop-opacity="0"/>
      </radialGradient>
      <radialGradient id="fam-gold" cx=".33" cy=".28" r=".77">
        <stop stop-color="#fffbba"/><stop offset=".35" stop-color="#ffe45c"/>
        <stop offset=".72" stop-color="#ffbd1a"/><stop offset=".92" stop-color="#ec8611"/>
        <stop offset="1" stop-color="#ffcb30"/>
      </radialGradient>
      <path id="fam-shell" d="M80 120Q83 92 97 71Q107 55 137 49Q176 48 187 60
        Q210 85 217 119Q226 156 223 191Q221 213 216 236Q213 251 216 270
        Q233 287 245 291Q214 287 190 286Q142 286 124 279Q105 272 88 249
        Q74 234 72 193Q71 158 99 118Z"/>
      <path id="fam-glint" d="M0-24Q3-3 17 0Q3 3 0 24Q-3 3-17 0Q-3-3 0-24Z"/>
    </defs>
    <circle cx="162" cy="157" r="156" fill="url(#fam-halo)"/>
    <g transform="translate(192 134) rotate(18)" fill="none" stroke="#ffe185">
      <circle r="116" stroke-width="4"/>
      <circle r="106" stroke-width="3.5" stroke-dasharray="1 9"/>
      <circle r="98" stroke-width="3"/>
      <path d="M0-98 85 49H-85ZM0 98 85-49H-85Z" stroke-width="3"/>
      <path d="M0-98 85-49V49L0 98-85 49V-49Z" stroke-width="2"/>
      ${[0,60,120,180,240,300].map(deg => `<path transform="rotate(${deg})"
        d="M0-126 7-114 0-102-7-114Z" fill="#534327" stroke-width="3"/>`).join('')}
    </g>
    <g class="fam-body" fill="#341e12">
      <use href="#fam-shell" fill="#ffd341" stroke="#ffec90" stroke-width="15"/>
      <use href="#fam-shell" fill="url(#fam-gold)" stroke="#36200f" stroke-width="7"/>
      <path d="M112 70Q138 52 171 60M85 205Q79 177 95 144"
        fill="none" stroke="#fffbb7" stroke-width="4"/>
      <path d="M212 148Q217 173 208 226Q204 254 210 270Q129 293 88 237
        Q107 283 194 279L220 282 213 271Q209 252 214 224Q223 179 212 148Z" fill="#ffdf51"/>
      <g class="fam-think">
        <path d="M106 89 139 98" stroke="#341e12" stroke-width="10"/>
        <circle cx="115" cy="99" r="8"/>
        ${hand('M141 159 111 184 68 156 84 125M68 156 55 131M68 156 41 149')}
        <g fill="#fff9bb" stroke="#5c3712" stroke-width="3" paint-order="stroke">
          <path d="M17 50C19 16 75 18 74 51 74 74 53 71 52 87H37C37 63 58 65 58 49 58 35 34 35 33 50Z"/>
          <circle cx="44" cy="104" r="9"/>
        </g>
      </g>
      <g class="fam-surprise">
        <circle cx="123" cy="94" r="19" fill="#fffdeb" stroke="#341e12" stroke-width="7"/>
        <circle cx="117" cy="94" r="11"/>
        <circle cx="120" cy="90" r="3.8" fill="white"/>
        ${hand('M154 162Q88 210 42 139L13 143M42 139 16 116M42 139 46 103')}
        <path d="M72 62 55 25M51 81 16 64" fill="none" stroke="#fff5a7" stroke-width="12"/>
      </g>
      <g class="fam-joy">
        <path d="M105 100Q119 73 137 96" fill="none" stroke="#341e12" stroke-width="10"/>
        ${hand('M151 164Q60 186 42 86L15 68M42 86 34 52M42 86 60 58')}
        <g class="fam-stars" fill="#fff9b1">
          <use href="#fam-glint" x="88" y="39"/>
          <use href="#fam-glint" x="265" y="77"/>
          <use href="#fam-glint" x="259" y="222"/>
        </g>
      </g>
    </g>
  </svg>`;

  window.Familiar = { icon: () => icon };
})();
