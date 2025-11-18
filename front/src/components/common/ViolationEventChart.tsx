import { ChartConfig, ChartContainer, ChartTooltip } from "@/components/ui/chart"
import Typography from "@/components/ui/typography"
import { Pie, PieChart, Sector } from "recharts"
import { ViolationCodeList, ViolationCodeType } from "@/types/schema"
import Odometer from "react-odometerjs"
import 'odometer/themes/odometer-theme-default.css';

// 팔레트: index.css의 사전 정의된 차트 색상 사용 (진한 1 -> 옅은 7)
const chartPalette = [
  "var(--color-chart-1)",
  "var(--color-chart-2)",
  "var(--color-chart-3)",
  "var(--color-chart-4)",
  "var(--color-chart-5)",
  "var(--color-chart-6)",
  "var(--color-chart-7)"
]

type ViolationEventChartMode = "entire" | "cctv"

interface ViolationEventChartProps {
  type?: ViolationEventChartMode
  todayByType?: {
    typeCode: string
    typeName: string
    count: number
  }[]
  todayTotal?: number
  total?: number
}

/**
 * 커스텀 Tooltip Content (차트 바깥쪽으로 표시 + 위반 코드 + 색상 + 건수 + 퍼센트)
 */
function CustomTooltipContent({ active, payload, coordinate }: Readonly<{
  active?: boolean
  payload?: Array<{
    value?: number
    name?: string
    payload?: { code?: string; label?: string; fill?: string; percentage?: string }
  }>
  coordinate?: { x?: number; y?: number }
}>) {
  if (!active || !payload?.length) {
    return null
  }

  const item = payload[0]
  const data = item?.payload
  const label = data?.label ?? ""
  const fill = data?.fill ?? "#e5e7eb"
  const percentage = data?.percentage ?? "0.0"
  const value = item?.value ?? 0

  // 차트 바깥쪽으로 위치 조정 (차트 너비를 고려하여 오른쪽으로 이동)
  const tooltipX = coordinate?.x ? coordinate.x + 20 : undefined
  const tooltipY = coordinate?.y ? coordinate.y - 50 : undefined

  return (
    <div
      className="border-border/50 bg-background rounded-lg border px-3 py-2 text-xs shadow-xl z-50 min-w-[180px]"
      style={{
        position: "absolute",
        left: tooltipX,
        top: tooltipY,
        pointerEvents: "none"
      }}
    >
      <div className="flex flex-col gap-2">
        {/* 위반 코드와 색상 */}
        <div className="flex flex-row items-center gap-2">
          <div 
            className="h-4 w-4 rounded-sm flex-shrink-0" 
            style={{ backgroundColor: fill }}
          />
          <div>
            <span className="text-foreground font-semibold text-sm">{label}</span>
          </div>
        </div>
        {/* 건수와 퍼센트 */}
        <div className="flex flex-row gap-1">
          <span className="text-foreground font-mono font-medium">
            {typeof value === "number" ? value.toLocaleString() : String(value)}건
          </span>
          <span className="text-muted-foreground text-xs">
            ({percentage}%)
          </span>
        </div>
      </div>
    </div>
  )
}




export default function ViolationEventChart({
  type = "entire",
  todayByType,
  todayTotal,
  total
}: Readonly<ViolationEventChartProps>) {
  /**
   * 위반 코드별 건수 정렬 (todayByType 배열에서 데이터 추출)
   */
  const baseByType = todayByType ?? []
  const displayTotal = type === "cctv" ? total ?? 0 : todayTotal ?? 0

  const sortedByCount = baseByType
    .map((item) => ({
      code: item.typeCode as ViolationCodeType,
      count: item.count,
      typeName: item.typeName
    }))
    .sort((a, b) => b.count - a.count)

  /**
   * 위반 코드별 색상 할당
   */
  const rankColorByCode = sortedByCount.reduce<Record<ViolationCodeType, string>>((acc, item, index) => {
    acc[item.code] = chartPalette[index] ?? chartPalette[chartPalette.length - 1]
    return acc
  }, {} as Record<ViolationCodeType, string>)

  /**
   * 위반 코드별 건수 데이터 생성
   */
  const chartData = sortedByCount.map((item) => ({
    code: item.code,
    label: item.typeName,
    count: item.count,
    fill: rankColorByCode[item.code],
    percentage: displayTotal > 0 ? ((item.count / displayTotal) * 100).toFixed(1) : "0.0"
  }))

  /**
   * 차트 설정
   */
  const chartConfig: ChartConfig = {
    totalViolation: {
      label: "총 위반 건수"
    },
    ...Object.entries(ViolationCodeList).reduce((acc, [code, label]) => {
      const typedCode = code as ViolationCodeType
      acc[typedCode] = {
        label,
        color: rankColorByCode[typedCode] ?? "#e5e7eb" // 데이터가 0이거나 순위 밖이면 중립색
      }
      return acc
    }, {} as Record<string, { label: string; color: string }>)
  } satisfies ChartConfig

  /**
   * Hover 시 확대되는 Active Shape (부드러운 애니메이션)
   */
  const renderActiveShape = (props: unknown) => {
    const shapeProps = props as {
      cx: number
      cy: number
      innerRadius: number
      outerRadius: number
      startAngle: number
      endAngle: number
      fill: string
    }
    const { cx, cy, innerRadius, outerRadius, startAngle, endAngle, fill } = shapeProps
    const expandedOuterRadius = outerRadius + 10 // 10px 확대
    
    return (
      <g>
        <Sector
          cx={cx}
          cy={cy}
          innerRadius={innerRadius}
          outerRadius={expandedOuterRadius}
          startAngle={startAngle}
          endAngle={endAngle}
          fill={fill}
          stroke={fill}
          strokeWidth={2}
        />
      </g>
    )
  }

  return (
    <div className="p-4">
      {/* 제목 렌더링 */}
      <Typography type="h2">비정상 주행 탐지 내역</Typography>

      {/* 차트와 목록 배치 - type에 따라 다르게 */}
      {displayTotal === 0 ? (
        <div className="mx-auto flex flex-1 text-muted-foreground">
          현재까지 탐지된 비정상 주행 내역이 없습니다
        </div>
      ) : (
        <>
          {type === "cctv" ? (
            // CCTV 모드: 가로 배치
            <div className="flex flex-col lg:flex-row ">
              {/* 차트 렌더링 */}
              <div className="relative flex-none w-[300px] h-[250px]">
                <ChartContainer config={chartConfig} className="h-full w-full">
                  <PieChart>
                    <ChartTooltip 
                      cursor={false} 
                      content={<CustomTooltipContent />} 
                    />
                    <Pie 
                      data={chartData} 
                      dataKey="count" 
                      nameKey="code" 
                      innerRadius={60} 
                      strokeWidth={5}
                      activeShape={renderActiveShape}
                      animationDuration={300}
                    />
                  </PieChart>
                </ChartContainer>
                {/* Odometer를 차트 중앙에 오버레이 */}
                <div className="absolute left-1/2 top-1/2 flex -translate-x-1/2 -translate-y-1/2 flex-col items-center justify-center">
                  <div className="text-3xl font-bold text-foreground">
                    <Odometer value={displayTotal} format="(,ddd)" />
                  </div>
                  <div className="mt-1.5 text-sm text-muted-foreground">위반 건수</div>
                </div>
              </div>

              {/* 위반 코드별 건수 목록 렌더링 */}
              {displayTotal > 0 && (
                <div className="flex flex-col gap-4 flex-1">
                    {chartData.map((item) => (
                      <div key={item.code} className="flex items-center gap-2">
                        <div className="h-4 w-4 rounded-sm flex-shrink-0" style={{ backgroundColor: item.fill }} />
                        <span className="text-sm text-default-black flex-1">{item.label}</span>
                        <span className="text-sm font-medium text-default-black">{item.count.toLocaleString()}건</span>
                      </div>
                    ))}
                </div>
              )}
            </div>
          ) : (
            // Entire 모드: 세로 배치 (원래 레이아웃)
            <>
              {/* 차트 렌더링 */}
              <div className="relative mx-auto aspect-square max-h-[250px]">
                <ChartContainer config={chartConfig} className="h-full w-full [&_.recharts-sector]:transition-all [&_.recharts-sector]:duration-300 [&_.recharts-sector]:ease-in-out">
                  <PieChart>
                    <ChartTooltip 
                      cursor={false} 
                      content={<CustomTooltipContent />} 
                    />
                    <Pie 
                      data={chartData} 
                      dataKey="count" 
                      nameKey="code" 
                      innerRadius={60} 
                      strokeWidth={5}
                      activeShape={renderActiveShape}
                      animationDuration={300}
                    />
                  </PieChart>
                </ChartContainer>
                {/* Odometer를 차트 중앙에 오버레이 */}
                <div className="absolute left-1/2 top-1/2 flex -translate-x-1/2 -translate-y-1/2 flex-col items-center justify-center">
                  <div className="text-3xl font-bold text-foreground">
                    <Odometer value={displayTotal} format="(,ddd)" />
                  </div>
                  <div className="mt-1.5 text-sm text-muted-foreground">위반 건수</div>
                </div>
              </div>

              {/* 위반 코드별 건수 목록 렌더링 */}
              {displayTotal > 0 && (
                <div className="flex flex-col gap-3">
                  {chartData.map((item) => (
                    <div key={item.code} className="flex items-center gap-2">
                      <div className="h-4 w-4 rounded-sm flex-shrink-0" style={{ backgroundColor: item.fill }} />
                      <span className="text-sm text-default-black flex-1">{item.label}</span>
                      <span className="text-sm font-medium text-default-black">{item.count.toLocaleString()}건</span>
                    </div>
                  ))}
                </div>
              )}
            </>
          )}
        </>
      )}
    </div>
  )
}
