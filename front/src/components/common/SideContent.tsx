import { Sheet, SheetContent, SheetHeader, SheetTitle } from "@/components/ui/sheet"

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
  noPortal?: boolean
  widthClass?: string
}

export function SideContent({
  open,
  onOpenChange,
  title,
  children,
  overlay = true,
  side = "right",
  className,
  noPortal = false,
  widthClass,
}: Readonly<SideContentProps>) {
  return (
    <Sheet open={open} onOpenChange={onOpenChange} modal={!noPortal}>
      <SheetContent
        side={side}
        overlay={overlay}
        noPortal={noPortal}
        onInteractOutside={(e) => {
          e.preventDefault()
        }}
        className={
          (noPortal
            ? "inset-y-2 right-4 h-[calc(100%-6rem)] "
            : "inset-y-0 right-0 h-full ") +
          // 기본 폭 (fallback)
          (widthClass ? "" : "w-[330px] sm:w-[500px] ") +
          // SheetContent 내부 sm:max-w-sm를 무효화하여 사용자 지정 폭 허용
          (widthClass ? "sm:max-w-none " + widthClass + " " : "") +
          "rounded-xl border shadow-2xl bg-white " +
          (className ?? "")
        }
      >
        <SheetHeader className="flex justify-between flex-shrink-0">
          <SheetTitle className="text-2xl font-bold">{title}</SheetTitle>
        </SheetHeader>
        <div className="overflow-y-auto flex-1">{children}</div>
      </SheetContent>
    </Sheet>
  )
}
