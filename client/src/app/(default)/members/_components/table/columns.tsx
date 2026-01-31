"use client";

import { ColumnDef } from "@tanstack/react-table";

export type Member = {
  id: number;
  first_name: string;
  last_name: string;
  birthdate: string;
};

export const columns: ColumnDef<Member>[] = [
  {
    accessorKey: "id",
    header: "ID",
  },
  {
    accessorKey: "first_name",
    header: "First Name",
  },
  {
    accessorKey: "last_name",
    header: "Last Name",
  },
  {
    accessorKey: "birthdate",
    header: "Birthdate",
  },
];
