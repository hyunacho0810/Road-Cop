import { ArrowRight, ChevronRight, Search, X } from "lucide-react"
import { Input } from "@/components/ui/input"
import { useState } from "react"

interface SearchBarProps {
  placeholder?: string
  value?: string
  onChange?: (value: string) => void
  onSubmit?: (value: string) => void
  mode?: "search" | "submit" | "mini-submit"
}

export default function SearchBar({
  placeholder = "코드를 입력하세요",
  value: controlledValue,
  onChange,
  onSubmit,
  mode = "submit"
}: Readonly<SearchBarProps>) {
  const [internalValue, setInternalValue] = useState("")
  const value = controlledValue ?? internalValue


  /** 내용 입력 시 내용 변경 이벤트 핸들러 */
  const handleChange = (newValue: string) => {
    setInternalValue(newValue)
    onChange?.(newValue)
  }

  /** 삭제 버튼 클릭 시 내용 삭제 이벤트 핸들러 */
  const handleClear = () => {
    setInternalValue("")
    onChange?.("")
  }


  /** 제출 버튼 클릭 시 내용 제출 이벤트 핸들러 */
  const handleSubmit = (e?: React.FormEvent) => {
    e?.preventDefault()
    onSubmit?.(value)
  }

  const isMiniSubmit = mode === "mini-submit"

  return (
    <form onSubmit={handleSubmit}>
      <div className="relative">
        <Input
          type="text"
          placeholder={placeholder}
          value={value}
          onChange={(e) => handleChange(e.target.value)}
          className={`${
            isMiniSubmit ? "min-w-[20vw] min-h-[40px] pr-12 text-sm" : "min-w-[40vw] min-h-[60px] pr-16 text-lg"
          } bg-default-white border-border rounded-full shadow-sm focus-visible:ring-1 focus-visible:ring-background-gray my-4`}
        />
        <div className="absolute inset-y-0 right-3 flex items-center gap-2">
          {mode === "search" ? (
            <>
              {value ? (
                <>
                  <X
                    className="h-5 w-5 text-default-black cursor-pointer hover:text-muted-foreground"
                    onClick={handleClear}
                    aria-label="삭제"
                  />
                  <span className="sr-only">삭제</span>
                </>
              ) : null}
              <Search
                className="w-5 h-5 text-default-black cursor-pointer hover:text-muted-foreground"
                onClick={handleSubmit}
                aria-label="검색"
              />
              <span className="sr-only">검색</span>
            </>
          ) : (
            <>
            {isMiniSubmit ? (
              <>
              <ArrowRight className="w-4 h-4 text-default-black cursor-pointer hover:text-muted-foreground" onClick={handleSubmit} aria-label="제출" />
              <span className="sr-only">제출</span>
              </>
            ) : (
              <>
              <ChevronRight className="w-4 h-4 text-default-black cursor-pointer hover:text-muted-foreground" onClick={handleSubmit} aria-label="제출" />
              <span className="sr-only">제출</span>
              </>
            )}
            </>
          )}
        </div>
      </div>
    </form>
  )
}
