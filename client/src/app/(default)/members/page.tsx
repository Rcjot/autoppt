import { columns, Member } from "./_components/table/columns";
import { DataTable } from "./_components/table/data-table";

async function getData(): Promise<Member[]> {
  return [
    {
      id: 1,
      first_name: "test",
      last_name: "testname",
      birthdate: "2023-02-23",
    },
  ];
}

export default async function MembersPage() {
  const data = await getData();

  return <DataTable columns={columns} data={data} />;
}
