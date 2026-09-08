"use client";

import * as React from "react";
import { columns, Member } from "./_components/table/columns";
import { DataTable } from "@/components/data-table/data-table";
import { MemberForm } from "@/components/ui/member-form";
import { Plus } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useSearchParams, useRouter, usePathname } from "next/navigation";

interface PaginatedResponse<T> {
  items: T[];
  meta: {
    currentPage: number;
    pageSize: number;
    totalItems: number;
    totalPages: number;
    hasNext: boolean;
    hasPrev: boolean;
  };
}

async function getMembers(page: number, limit: number, search: string): Promise<PaginatedResponse<Member>> {
  const params = new URLSearchParams({
    page: String(page),
    limit: String(limit),
  });
  if (search) {
    params.set("search", search);
  }
  const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/members/?${params.toString()}`, {
    cache: "no-store",
  });
  return res.json();
}

export function MembersPageClient() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const pathname = usePathname();
  const page = Number(searchParams.get("page")) || 1;
  const limit = Number(searchParams.get("limit")) || 10;
  const search = searchParams.get("search") || "";

  const [data, setData] = React.useState<PaginatedResponse<Member> | null>(null);
  const [memberFormOpen, setMemberFormOpen] = React.useState(false);
  const [editingMember, setEditingMember] = React.useState<Member | null>(null);
  const [isEditing, setIsEditing] = React.useState(false);
  const [refreshKey, setRefreshKey] = React.useState(0);

  React.useEffect(() => {
    getMembers(page, limit, search).then(setData);
  }, [page, limit, search, refreshKey]);

  const handleCreate = () => {
    setEditingMember(null);
    setIsEditing(false);
    setMemberFormOpen(true);
  };

  const handleEdit = React.useCallback((member: Member) => {
    setEditingMember(member);
    setIsEditing(true);
    setMemberFormOpen(true);
  }, []);

  const handleSubmit = async (formData: {
    first_name: string;
    last_name: string;
    birthdate: string;
    sex: "male" | "female";
    include_birthday: boolean;
  }) => {
    const url = isEditing && editingMember
      ? `${process.env.NEXT_PUBLIC_API_URL}/members/${editingMember.id}`
      : `${process.env.NEXT_PUBLIC_API_URL}/members/`;

    const method = isEditing ? "PATCH" : "POST";

    const res = await fetch(url, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(formData),
    });

    if (!res.ok) {
      throw new Error("Failed to save member");
    }

    setRefreshKey(prev => prev + 1);
  };

  // Convert Member to MemberFormData for editing
  const formInitialData = editingMember ? {
    first_name: editingMember.first_name,
    last_name: editingMember.last_name,
    birthdate: editingMember.birthdate,
    sex: editingMember.sex as "male" | "female",
    include_birthday: editingMember.include_birthday,
  } : null;

  const tableColumns = React.useMemo(() => columns({ onEdit: handleEdit }), [handleEdit]);

  const handleSearch = React.useCallback((value: string) => {
    const params = new URLSearchParams(searchParams.toString());
    if (value) {
      params.set("search", value);
    } else {
      params.delete("search");
    }
    params.set("page", "1");
    router.push(`${pathname}?${params.toString()}`, { scroll: false });
  }, [router, pathname, searchParams]);

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold">Members</h1>
        <Button onClick={handleCreate}>
          <Plus className="mr-2 h-4 w-4" /> Add Member
        </Button>
      </div>
      {data && (
        <DataTable
          columns={tableColumns}
          data={data.items}
          page={data.meta.currentPage}
          hasNext={data.meta.hasNext}
          hasPrev={data.meta.hasPrev}
          search={search}
          onSearch={handleSearch}
        />
      )}
      <MemberForm
        open={memberFormOpen}
        onOpenChange={setMemberFormOpen}
        onSubmit={handleSubmit}
        initialData={formInitialData}
        isEditing={isEditing}
      />
    </div>
  );
}