import Typography from "@/components/ui/typography"
export default function ImageSection() {
  const imageSrc = "/images/violation_ex.png"

  return (
    <div>
      <Typography type="p" className="text-police-blue font-bold">위반 사진</Typography>
      <img src={imageSrc} alt="image" className="w-full h-full object-cover rounded-lg" />
    </div>
  )
}
