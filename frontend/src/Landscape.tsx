// Original West Sumatra landscape. Fixed coordinates keep details stable across renders.
export function Landscape() {
  return (
    <svg
      viewBox="0 0 820 320"
      className="landscape"
      aria-hidden="true"
      preserveAspectRatio="xMaxYMax meet"
    >
      <defs>
        <linearGradient id="sky" x2="0" y2="1">
          <stop stopColor="#beded5" />
          <stop offset=".52" stopColor="#ffe2a6" />
          <stop offset=".8" stopColor="#ffba67" />
        </linearGradient>
        <linearGradient id="roof" x2=".18" y2="1">
          <stop stopColor="#071d2e" />
          <stop offset=".6" stopColor="#173d49" />
          <stop offset="1" stopColor="#072636" />
        </linearGradient>
        <linearGradient id="fade">
          <stop stopColor="#f7f5ec" />
          <stop offset=".17" stopColor="#f7f5ec" stopOpacity=".95" />
          <stop offset=".48" stopColor="#f7f5ec" stopOpacity=".08" />
          <stop offset=".67" stopColor="#f7f5ec" stopOpacity="0" />
        </linearGradient>
        <pattern
          id="carving"
          width="14"
          height="12"
          patternUnits="userSpaceOnUse"
        >
          <path fill="#b94725" d="M0 0h14v12H0z" />
          <path fill="#ffc063" d="M0 6 7 0l7 6-7 6Z" />
          <path fill="#86341e" d="M4 6 7 2l3 4-3 4Z" />
        </pattern>
        <g id="palm">
          <path fill="currentColor" d="M-4 0Q5-46 1-86Q8-65 3 0Z" />
          {[-75, -44, -9, 26, 68, 105, -112].map((a, i) => (
            <path
              key={a}
              transform={`translate(1 -83) rotate(${a}) scale(${1 - (i % 3) * 0.11})`}
              fill="currentColor"
              d="M0 0Q4-37 47-37L31-31l5-5-14 10 3-7-12 16 1-7Z"
            />
          ))}
        </g>
      </defs>
      <path fill="url(#sky)" d="M0 0h820v320H0z" />
      <circle cx="412" cy="121" r="69" fill="#fff4bf" opacity=".26" />
      <circle cx="412" cy="121" r="56" fill="#fff7cf" />
      <path
        className="clouds"
        fill="#fff8d9"
        opacity=".74"
        d="M175 92q33-4 55-5 28-23 45-9 35-14 48 5l85 9ZM486 63l57-6q32-36 59-7 22-5 32 6l74 7ZM673 97q22-9 36-7 39-31 66 0l45 7Z"
      />
      <path
        fill="#759a87"
        d="m0 178 213-82 91 35 35-10 65 31 83-35 70 7 112-42 79 29 72-9v218H0Z"
      />
      <path
        fill="#417f79"
        d="m0 194 200-56 30-22 56-23 20 6 19 18 52 23 37 21 84 6 322-61v214H0Z"
      />
      <path
        fill="#95b9a0"
        d="m286 93 26 30 55 35-48-40 63 37 32 6-89-44-19-18Z"
      />
      <path
        fill="#276c68"
        d="M0 192q94-48 216-56l139 41 97 7 135-38 176-25 57-10v209H0Z"
      />
      <path fill="#edcb83" d="M0 188h575l-11 58H0Z" />
      {Array.from({ length: 14 }, (_, i) => (
        <path
          key={i}
          d={`M${307 + ((i * 47) % 110)} ${190 + i * 3}h${12 + ((i * 29) % 72)}`}
          stroke="#fff8c4"
          strokeWidth="2"
        />
      ))}
      <path fill="#338678" d="M0 181q96-41 189-19t216 36Q327 234 0 246Z" />
      <path
        fill="#0d5550"
        d="M0 197q158-24 226 2t183 19l219-46 192-45v193H0Z"
      />
      {[0, 1, 2, 3, 4, 5].map((i) => (
        <path
          key={i}
          d={`M0 ${217 + i * 16}Q150 ${192 + i * 25} 294 ${224 + i * 15}T596 ${206 + i * 13}`}
          stroke={i % 2 ? "#459879" : "#b3bd67"}
          fill="none"
          strokeWidth={i + 3}
        />
      ))}
      <g color="#164e44">
        <use href="#palm" transform="translate(463 224) scale(.7)" />
        <use href="#palm" transform="translate(789 217) scale(1.15)" />
      </g>
      <g transform="translate(431 4)">
        <path fill="#123a35" d="M40 220h275v50H40z" />
        {Array.from({ length: 12 }, (_, i) => (
          <rect
            key={i}
            x={42 + 24 * i}
            y="219"
            width="7"
            height="49"
            fill="#773321"
          />
        ))}
        <path
          fill="#c45425"
          stroke="#612d20"
          strokeWidth="4"
          d="M28 157h303l-10 77H39Z"
        />
        <path fill="url(#carving)" d="M34 167h294v13H34zM39 215h282v13H39z" />
        {Array.from({ length: 12 }, (_, i) => (
          <g key={i} transform={`translate(${40 + i * 23.5} 181)`}>
            <path fill="#ffb34c" d="M0 0h19v32H0Z" />
            <path fill="#492426" d="M3 2h13v28H3Z" />
            <path stroke="#ed8137" d="M9 2v28M3 10h13" />
            <path fill="#813326" d="M19-15h4v67h-4Z" />
          </g>
        ))}
        <path
          fill="url(#roof)"
          stroke="#102a32"
          strokeWidth="3"
          d="M-12 67Q56 139 86 42Q165 161 260 40Q283 137 373 50L330 164H25Z"
        />
        <path
          d="M-12 67Q56 139 86 42Q165 161 260 40Q283 137 373 50"
          fill="none"
          stroke="#f8c069"
          strokeWidth="3"
        />
        <path
          d="M3 92q62 65 84-28 79 112 171 0 29 85 100 13M20 150h317M24 161h308"
          fill="none"
          stroke="#518184"
          strokeWidth="2"
        />
        <path
          d="M36 155Q93 147 109 91Q160 156 233 92Q255 146 314 155Z"
          fill="#0d2832"
          stroke="#cf7634"
          strokeWidth="2"
        />
        <path fill="#e48b36" d="M17 159h319l-6 7H24Z" />
        <path
          fill="#853b23"
          stroke="#fbb954"
          strokeWidth="3"
          d="M122 175Q168 144 178 91Q188 146 234 175Z"
        />
        <path fill="url(#carving)" d="m145 168 33-44 34 44Z" />
        <path fill="#602522" d="M149 176h58v61h-58Z" />
        <path fill="#11262b" d="M162 179h32v57h-32Z" />
        <path stroke="#f7b747" strokeWidth="4" d="M153 175v62m50-62v62" />
        <path fill="#e7a451" d="M151 228h54l28 46H123Z" />
        {Array.from({ length: 7 }, (_, i) => (
          <path
            key={i}
            d={`M${151 - 3.5 * i} ${230 + 6 * i}h${54 + 7 * i}`}
            stroke="#833a23"
            strokeWidth="3"
          />
        ))}
      </g>
      <path fill="#407c46" d="M342 303q48-65 257-43l221-13v73H302Z" />
      <path
        fill="#c7b958"
        d="M374 314q85-62 309-47-217 1-268 49Zm57 6q68-49 324-48-210 9-275 48Z"
      />
      <g color="#093b36">
        <use
          href="#palm"
          transform="translate(761 290) rotate(8) scale(1.45)"
        />
        <use
          href="#palm"
          transform="translate(794 300) rotate(-12) scale(.95)"
        />
        <use href="#palm" transform="translate(388 283) scale(.85)" />
      </g>
      <path
        fill="#073c39"
        d="M0 236q162-34 281 19 54-34 78 12 38-18 76 30l85 23H0Zm550 84q101-31 146-29 34-45 57-26 37-35 67-32v87Z"
      />
      <path
        d="M338 52q10-1 14 7 4-8 15-10m-49-15q8 0 10 5 5-6 11-7m90 41q8-2 10 4 5-7 13-7"
        fill="none"
        className="birds"
        stroke="#184946"
        strokeWidth="2.6"
        strokeLinecap="round"
      />
      <path fill="url(#fade)" d="M0 0h820v320H0Z" />
    </svg>
  );
}
