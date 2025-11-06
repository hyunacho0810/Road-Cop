import {
  Pagination,
  PaginationContent,
  PaginationItem,
  PaginationLink,
  PaginationNext,
  PaginationPrevious,
} from "@/components/ui/pagination"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow
} from "@/components/ui/table"
import { ViolationListMockData } from "@/mocks/data/Violation"


export default function ViolationList() {
  return (
    <div className="flex flex-col gap-4"
    >
      {/* 위반 목록 */}
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead className="w-[100px]">번호</TableHead>
            <TableHead>위반 코드</TableHead>
            <TableHead>차량 번호</TableHead>
            <TableHead>위반 유형</TableHead>
            <TableHead>발생 시간</TableHead>
            <TableHead>차량번호</TableHead>
            <TableHead className="text-right"> </TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {ViolationListMockData.items.map((violation) => (
            <TableRow key={violation.violationId}>
              <TableCell className="font-medium">{violation.noticeNumber}</TableCell>
              <TableCell>{violation.carNumber}</TableCell>
              <TableCell>{violation.violationName}</TableCell>
              <TableCell>{violation.detectedAt}</TableCell>
              <TableCell className="text-right"><button>상세보기</button></TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>

      {/* 페이지네이션 */}
      <Pagination>
        <PaginationContent>
          <PaginationItem>
            <PaginationPrevious href="#" className="rounded-none" />
          </PaginationItem>
          <PaginationItem>
            <PaginationLink
              href="#"
              isActive
              className="border-primary! rounded-none border-0 border-b-2 bg-transparent! !shadow-none"
            >
              1
            </PaginationLink>
          </PaginationItem>
          <PaginationItem>
            <PaginationLink href="#" className="rounded-none">
              2
            </PaginationLink>
          </PaginationItem>
          <PaginationItem>
            <PaginationLink href="#" className="rounded-none">
              3
            </PaginationLink>
          </PaginationItem>
          <PaginationItem>
            <PaginationNext href="#" className="rounded-none" />
          </PaginationItem>
        </PaginationContent>
      </Pagination>
    </div>
  )
}
