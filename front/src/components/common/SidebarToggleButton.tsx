import { TriangleAlert } from "lucide-react"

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
      className="fixed right-3 top-1/7 -translate-y-1/2 z-50 select-none flex items-center gap-2
                 rounded-l-xl border border-background-gray border-4 shadow-2xl bg-default-white backdrop-blur 
                 px-3 py-2 text-sm font-medium text-default-black hover:bg-muted hover:cursor-pointer
                 transition-colors"
    >
      <TriangleAlert className="text-heatmap-level-6 size-5" />
      {open ? "" : "비정상 주행 현황"}
    </button>
  )
}
