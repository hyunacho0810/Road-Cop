interface BackgroundDecoProps {
  type?: 'full' | 'inside-bg'
}

export default function BackgroundDeco( { type = 'full' }: BackgroundDecoProps ) {
  return (
    <div className={`${type==='full' ? 'fixed inset-0' : 'absolute inset-0'} pointer-events-none overflow-hidden bg-dark-navy`}>
      {/* Top right corner decoration */}
      <svg
        className="absolute top-0 right-0 w-full h-auto"
        viewBox="0 0 1440 120"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        preserveAspectRatio="xMaxYMin slice"
      >
        {/* Circle */}
        <circle cx="780" cy="60" r="20" stroke="white" strokeWidth="4" fill="none" />

        {/* Diagonal stripes */}
        <rect x="1000" y="60" width="30" height="20" fill="white" transform="skewX(-20)" />
        <rect x="1040" y="60" width="30" height="20" fill="white" transform="skewX(-20)" />
        <rect x="1080" y="60" width="30" height="20" fill="white" transform="skewX(-20)" />
        <rect x="1120" y="60" width="30" height="20" fill="white" transform="skewX(-20)" />
        <rect x="1160" y="60" width="30" height="20" fill="white" transform="skewX(-20)" />

        {/* Connecting lines after stripes */}
        <line x1="800" y1="60" x2="1201" y2="60" stroke="white" strokeWidth="4" />
        <line x1="1200" y1="60" x2="1241" y2="90" stroke="white" strokeWidth="4" />
        <line x1="1240" y1="90" x2="1440" y2="90" stroke="white" strokeWidth="4" />
      </svg>

      {/* Bottom left corner decoration */}
      <svg
        className="absolute bottom-0 left-0 w-full h-auto"
        viewBox="0 0 1440 120"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        preserveAspectRatio="xMinYMax slice"
      >
        {/* Mirror of the updated top group (horizontal + vertical flip) */}
        <g transform="scale(-1,-1) translate(-1440,-120)">
          {/* Circle */}
          <circle cx="780" cy="60" r="20" stroke="white" strokeWidth="4" fill="none" />

          {/* Diagonal stripes (rectangles with skew) */}
          <rect x="1000" y="60" width="30" height="20" fill="white" transform="skewX(-20)" />
          <rect x="1040" y="60" width="30" height="20" fill="white" transform="skewX(-20)" />
          <rect x="1080" y="60" width="30" height="20" fill="white" transform="skewX(-20)" />
          <rect x="1120" y="60" width="30" height="20" fill="white" transform="skewX(-20)" />
          <rect x="1160" y="60" width="30" height="20" fill="white" transform="skewX(-20)" />

          {/* Connecting lines after stripes */}
          <line x1="800" y1="60" x2="1201" y2="60" stroke="white" strokeWidth="4" />
          <line x1="1200" y1="60" x2="1241" y2="90" stroke="white" strokeWidth="4" />
          <line x1="1240" y1="90" x2="1440" y2="90" stroke="white" strokeWidth="4" />
        </g>
      </svg>
    </div>
  )
}
