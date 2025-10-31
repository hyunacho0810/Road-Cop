import { Sheet, SheetClose, SheetContent, SheetHeader, SheetTitle } from "@/components/ui/sheet"

/**
 * 
 * @param open 팝업 열림 여부
 * @param onOpenChange 팝업 열림 여부 변경 핸들러
 * @param title 팝업 제목
 * @param children 팝업 내용
 * @param overlay 배경 표시 여부
 * @param side 팝업 위치
 * @param className 팝업 스타일 클래스
 * @param showClose 닫기 버튼 표시 여부
 * @returns SideContent 컴포넌트
 */
interface SideContentProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  title?: React.ReactNode
  children?: React.ReactNode
  overlay?: boolean
  side?: "top" | "right" | "bottom" | "left"
  className?: string
  showClose?: boolean
}

export function SideContent({
  open,
  onOpenChange,
  title,
  children,
  overlay = true,
  side = "right",
  className,
  showClose = true,
}: Readonly<SideContentProps>) {
  return (
    <Sheet open={open} onOpenChange={onOpenChange}>
      <SheetContent
        side={side}
        overlay={overlay}
        className={
          "inset-y-4 right-4 h-[calc(100%-2rem)] w-[360px] sm:w-[420px] rounded-xl border shadow-2xl bg-white " +
          (className ?? "")
        }
      >
        <SheetHeader className="flex items-center justify-between p-4 flex-shrink-0">
          <SheetTitle>{title}</SheetTitle>
          {/* {showClose ? (
            <SheetClose className="inline-flex items-center justify-center rounded-md border px-2.5 py-1.5 text-sm hover:bg-muted" aria-label="Close">
              ✕
            </SheetClose>
          ) : null} */}
        </SheetHeader>
        <div className="p-4 overflow-y-auto flex-1">{children}</div>
      </SheetContent>
    </Sheet>
  )
}
