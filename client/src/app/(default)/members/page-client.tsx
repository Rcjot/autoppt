"use client";

import * as React from "react";
import { columns, Member } from "./_components/table/columns";
import { DataTable } from "./_components/table/data-table";
import { MemberForm } from "@/components/ui/member-form";
import { Plus } from "lucide-react";
import { Button } from "@/components/ui/button";

async function getMembers(): Promise<Member[]> {
  const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/members/`, {
    cache: "no-store",
  });
  return res.json();
}

export function MembersPageClient() {
  const [data, setData] = React.useState<Member[]>([]);
  const [memberFormOpen, setMemberFormOpen] = React.useState(false);
  const [editingMember, setEditingMember] = React.useState<Member | null>(null);
  const [isEditing, setIsEditing] = React.useState(false);
  const [refreshKey, setRefreshKey] = React.useState(0);

  React.useEffect(() => {
    getMembers().then(setData);
  }, [refreshKey]);

  const handleCreate = () => {
    setEditingMember(null);
    setIsEditing(false);
    setMemberFormOpen(true);
  };

  const handleEdit = (member: Member) => {
    setEditingMember(member);
    setIsEditing(true);
    setMemberFormOpen(true);
  };

  const handleSubmit = async (formData: {
    first_name: string;
    last_name: string;
    birthdate: string;
    sex: "male" | "female";
    include_birthday: boolean;
  }) => {
    const url = isEditing && editingMember
      ? `${process.env.NEXT_PUBLIC_API_URL}/members/${editingMember.id}`
      : `${process.env.NEXT_PUBLIC_API_URL}/members`;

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

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold">Members</h1>
        <Button onClick={handleCreate}>
          <Plus className="mr-2 h-4 w-4" /> Add Member
        </Button>
      </div>
      <DataTable columns={tableColumns} data={data} />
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