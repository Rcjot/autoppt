import { columns, Member } from "./_components/table/columns";
import { DataTable } from "./_components/table/data-table";

async function getData(): Promise<Member[]> {
  const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/members`, {
    cache: "no-store",
  });

  const data = await res.json();

  return data;
}

export default async function MembersPage() {
  const data = await getData();

  return <DataTable columns={columns} data={data} />;
}
