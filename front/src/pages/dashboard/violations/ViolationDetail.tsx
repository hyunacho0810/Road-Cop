import { useParams } from 'react-router-dom'

export default function ViolationDetailPage() {
  const { id } = useParams<{ id: string }>()
  
  return (
    <>
      <h1>ViolationDetailPage: {id}</h1>
    </>
  )
}