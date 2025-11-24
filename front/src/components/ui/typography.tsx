import { cn } from "@/lib/utils"

interface TypographyProps {
  children: React.ReactNode
  type: "h1" | "h2" | "h3" | "h4" | "p" | "large" | "small" | "muted" | "pale"
  className?: string
}

export default function Typography({ children, type, className }: Readonly<TypographyProps>) {
  switch (type) {
    case "h1":
      return <h1 className={cn("scroll-m-20 text-center text-[1.5rem] font-extrabold tracking-tight text-balance", className)}>{children}</h1>
    case "h2":
      return <h2 className={cn("scroll-m-20 text-[1.375rem] font-semibold tracking-tight first:mt-0", className)}>{children}</h2>
    case "h3":
      return <h3 className={cn("scroll-m-20 text-[1.25rem] font-semibold tracking-tight", className)}>{children}</h3>
    case "h4":
      return <h4 className={cn("scroll-m-20 text-[1.125rem] font-semibold tracking-tight", className)}>{children}</h4>
    case "p":
      return <p className={cn("leading-7", className)}>{children}</p>
    case "large":
      return <div className={cn("text-lg font-semibold", className)}>{children}</div>
    case "small":
      return <small className={cn("text-sm leading-none font-medium", className)}>{children}</small>
    case "muted":
      return <p className={cn("text-muted-foreground text-sm", className)}>{children}</p>
    case "pale":
      return <p className={cn("text-muted-foreground text-xs", className)}>{children}</p>
    default:
      return <div className={cn("", className)}>{children}</div>
  }
}
