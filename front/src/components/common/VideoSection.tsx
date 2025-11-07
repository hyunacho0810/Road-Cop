import { Table, TableBody, TableCell, TableRow } from "@/components/ui/table"

interface VideoSectionProps {
  videoSrc: string
  title: string
}

export default function VideoSection({ videoSrc, title }: Readonly<VideoSectionProps>) {
  return (
    <div className="bg-default-white border border-gray-300 h-full">
    <Table>
      <TableBody>
        <TableRow className="border-b">
          <TableCell className="font-bold text-police-blue bg-gray-50 text-center p-2">
            {title}
          </TableCell>
        </TableRow>
        <TableRow>
          <TableCell className="p-4">
              <video
                src={videoSrc} 
                controls
                muted
              />
          </TableCell>
        </TableRow>
      </TableBody>
    </Table>
  </div>
  )
}
