import Typography from "@/components/ui/typography"
export default function ImageSection({ imageSrc, title }: { imageSrc: string; title: string }) {
  return (
    <div className="bg-default-white border border-gray-300 rounded-lg flex flex-col h-full">
      <div className="border-b border-gray-300 flex-shrink-0">
        <Typography type="p" className="text-police-blue font-bold p-2">
          {title}
        </Typography>
      </div>
      <div className="flex items-center justify-center flex-1 p-2">
        <img 
          src={imageSrc} 
          alt="image" 
          className="max-w-full max-h-full object-contain" 
        />
      </div>
    </div>
  )
}
