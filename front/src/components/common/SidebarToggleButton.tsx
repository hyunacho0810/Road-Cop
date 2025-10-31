interface SidebarToggleButtonProps {
  open: boolean
  onToggle: () => void
}

export default function SidebarToggleButton({ open, onToggle }: Readonly<SidebarToggleButtonProps>) {
  return (
    <button
      type="button"
      onClick={onToggle}
      aria-label={open ? "사이드바 닫기" : "사이드바 열기"}
      className="fixed right-3 top-1/7 -translate-y-1/2 z-50 select-none
                 rounded-l-xl border shadow-2xl bg-white/95 backdrop-blur
                 px-3 py-2 text-sm font-medium text-foreground hover:bg-muted
                 transition-colors"
    >
      {open ? "" : "비정상 주행 현황"}
    </button>
  )
}


