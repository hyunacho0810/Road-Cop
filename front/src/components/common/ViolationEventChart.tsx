import { ChartConfig, ChartContainer, ChartTooltip, ChartTooltipContent } from "@/components/ui/chart";
import Typography from "@/components/ui/typography";
import { Label, Pie, PieChart } from "recharts";
import { ViolationCodeList, ViolationCodeType } from "@/types/schema";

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

/**
 * TODO: 실제 데이터 연동 필요
 */
const violationCounts: Record<ViolationCodeType, number> = {
  NO_TURN_SIGNAL: 18,
  SOLID_LINE_CHANGE: 15,
  SIMULTANEOUS_LANE_CHANGE: 12,
  LANE_CROSSING: 9,
  DOUBLE_LANE_CHANGE: 14,
  CONGESTED_LANE_CHANGE: 12,
  UNSAFE_DISTANCE_CHANGE: 16
}

/**
 * chart 렌더링 확인을 위한 임시 데이터
 */
const zeroViolationCounts: Record<ViolationCodeType, number> = {
  NO_TURN_SIGNAL: 0,
  SOLID_LINE_CHANGE: 0,
  SIMULTANEOUS_LANE_CHANGE: 0,
  LANE_CROSSING: 0,
  DOUBLE_LANE_CHANGE: 0,
  CONGESTED_LANE_CHANGE: 0,
  UNSAFE_DISTANCE_CHANGE: 0
}


/**
 * 위반 코드별 건수 정렬
 */
const sortedByCount = (Object.keys(ViolationCodeList) as ViolationCodeType[])
  .map((code) => ({ code, count: violationCounts[code] ?? 0 }))
  .sort((a, b) => b.count - a.count)
  .slice(0, 7)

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
  label: ViolationCodeList[item.code],
  count: item.count,
  fill: rankColorByCode[item.code]
}))

const totalCount = chartData.reduce((acc, curr) => acc + curr.count, 0)

/**
 * 위반 코드별 건수 데이터 생성
 */
const chartConfig: ChartConfig = {
  totalViolation: {
    label: "총 위반 건수",
  },
  ...Object.entries(ViolationCodeList).reduce((acc, [code, label]) => {
    const typedCode = code as ViolationCodeType
    acc[typedCode] = {
      label,
      color: rankColorByCode[typedCode] ?? "#e5e7eb" // 데이터가 0이거나 순위 밖이면 중립색
    }
    return acc
  }, {} as Record<string, { label: string; color: string }>),
} satisfies ChartConfig

export default function ViolationEventChart() {
  return (
    <div className="p-4">
      {/* 제목 렌더링 */}
      <Typography type="h2">비정상 주행 탐지 내역</Typography>

      {/* 차트 렌더링 */}
      {totalCount === 0 ? (
        <div className="mx-auto flex aspect-square items-center justify-center text-muted-foreground">
          현재까지 탐지된 비정상 주행 내역이 없습니다
        </div>
      ) : (
        <ChartContainer
            config={chartConfig}
            className="mx-auto aspect-square max-h-[250px]"
          >
            <PieChart>
              <ChartTooltip
                cursor={false}
                content={<ChartTooltipContent hideLabel />}
              />
              <Pie
                data={chartData}
                dataKey="count"
                nameKey="code"
                innerRadius={60}
                strokeWidth={5}
              >
                <Label
                  content={({ viewBox }) => {
                    if (viewBox && "cx" in viewBox && "cy" in viewBox) {
                      return (
                        <text
                          x={viewBox.cx}
                          y={viewBox.cy}
                          textAnchor="middle"
                          dominantBaseline="middle"
                        >
                          <tspan
                            x={viewBox.cx}
                            y={viewBox.cy}
                            className="fill-foreground text-3xl font-bold"
                          >
                            {totalCount.toLocaleString()}
                          </tspan>
                          <tspan
                            x={viewBox.cx}
                            y={(viewBox.cy || 0) + 24}
                            className="fill-muted-foreground"
                          >
                            위반 건수
                          </tspan>
                        </text>
                      )
                    }
                  }}
                />
              </Pie>
            </PieChart>
          </ChartContainer>
      )}

      {/* 위반 코드별 건수 목록 렌더링 */}
      {totalCount > 0 && (
        <div className="flex flex-col gap-3">
          {chartData.map((item) => (
            <div key={item.code} className="flex items-center gap-2">
              <div
                className="h-4 w-4 rounded-sm flex-shrink-0"
                style={{ backgroundColor: item.fill }}
              />
              <span className="text-sm text-default-black flex-1">
                {item.label}
              </span>
              <span className="text-sm font-medium text-default-black">
                {item.count.toLocaleString()}건
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

