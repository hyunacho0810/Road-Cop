import { z } from "zod"

/**
 * API 성공 응답 래퍼 스키마
 */
export const ApiResponseSchema = <T extends z.ZodTypeAny>(resultSchema: T) =>
  z.object({
    success: z.literal(true),
    message: z.string(),
    result: resultSchema
  })

/**
 * API 에러 응답 스키마
 */
export const ApiErrorResponseSchema = z.object({
  success: z.literal(false),
  message: z.string(),
  error: z.object({
    code: z.string(),
    details: z.any().optional()
  })
})

export type ApiErrorResponse = z.infer<typeof ApiErrorResponseSchema>

/**
 * 페이지네이션 응답 스키마
 * TODO: 페이지네이션 응답 스키마 수정
// export const PaginatedResponseSchema = <T extends z.ZodTypeAny>(itemSchema: T) =>
//   z.object({
//     success: z.literal(true),
//     message: z.string(),
//     result: z.object({
//       items: z.array(itemSchema),
//       total: z.number(),
//       page: z.number(),
//       size: z.number()
//     })
//   })

/**
 * API 응답 유니온 타입 (성공 or 에러)
 */
export const ApiUnionResponseSchema = <T extends z.ZodTypeAny>(resultSchema: T) =>
  z.union([ApiResponseSchema(resultSchema), ApiErrorResponseSchema])
  