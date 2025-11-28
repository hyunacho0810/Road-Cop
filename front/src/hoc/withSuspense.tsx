import Loading from "@/components/common/Loading";
import { Suspense, ComponentType } from "react";

interface WithSuspenseOptions {
  fallback?: React.ReactNode;
}

export default function withSuspense<T extends object>(
  Component: ComponentType<T>,
  options?: WithSuspenseOptions
) {
  return (props: T) => (
    <Suspense fallback={options?.fallback ?? <Loading />}>
      <Component {...props} />
    </Suspense>
  )
}