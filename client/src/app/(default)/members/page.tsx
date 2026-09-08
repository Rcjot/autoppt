import { MembersPageClient } from "./page-client";
import { Suspense } from "react";

export default async function MembersPage() {
  return (
    <Suspense fallback={<div>Loading...</div>}>
      <MembersPageClient />
    </Suspense>
  );
}