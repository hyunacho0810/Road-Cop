import { Table, TableBody, TableCell, TableRow } from "@/components/ui/table"

interface ImageSectionProps {
  imageSrc: string
  title: string
}

export default function ImageSection({ imageSrc, title }: Readonly<ImageSectionProps>) {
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
              <div className="flex items-center justify-center">
                <img
                  src={imageSrc} 
                  alt={title} 
                  className="max-w-full max-h-full object-contain" 
                />
              </div>
            </TableCell>
          </TableRow>
        </TableBody>
      </Table>
    </div>
  )
}
