import { MarriagesPageClient } from "./page-client";
import { Suspense } from "react";

export default async function MarriagesPage() {
  return (
    <Suspense fallback={<div>Loading...</div>}>
      <MarriagesPageClient />
    </Suspense>
  );
}