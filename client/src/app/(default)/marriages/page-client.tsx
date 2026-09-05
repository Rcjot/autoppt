"use client";

import * as React from "react";
import { columns, Marriage } from "./_components/table/columns";
import { DataTable } from "./_components/table/data-table";
import { MarriageForm } from "@/components/ui/marriage-form";
import { Plus } from "lucide-react";
import { Button } from "@/components/ui/button";

async function getMarriages(): Promise<Marriage[]> {
  const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/marriages/`, {
    cache: "no-store",
  });
  return res.json();
}

async function getMembers(): Promise<{ id: number; first_name: string; last_name: string }[]> {
  const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/members/`, {
    cache: "no-store",
  });
  return res.json();
}

export function MarriagesPageClient() {
  const [data, setData] = React.useState<Marriage[]>([]);
  const [members, setMembers] = React.useState<{ id: number; first_name: string; last_name: string }[]>([]);
  const [marriageFormOpen, setMarriageFormOpen] = React.useState(false);
  const [editingMarriage, setEditingMarriage] = React.useState<Marriage | null>(null);
  const [isEditing, setIsEditing] = React.useState(false);
  const [refreshKey, setRefreshKey] = React.useState(0);

  React.useEffect(() => {
    getMarriages().then(setData);
    getMembers().then(setMembers);
  }, [refreshKey]);

  const handleCreate = () => {
    setEditingMarriage(null);
    setIsEditing(false);
    setMarriageFormOpen(true);
  };

  const handleEdit = (marriage: Marriage) => {
    setEditingMarriage(marriage);
    setIsEditing(true);
    setMarriageFormOpen(true);
  };

  const handleSubmit = async (formData: {
    husband_id: number;
    wife_id: number;
    marriage_date: string;
  }) => {
    const url = `${process.env.NEXT_PUBLIC_API_URL}/marriages/`;

    const method = isEditing ? "PATCH" : "POST";

    // For PATCH, we need to include husband_id and wife_id as query params
    const queryParams = isEditing && editingMarriage
      ? `?husband_id=${editingMarriage.husband.id}&wife_id=${editingMarriage.wife.id}`
      : "";

    const res = await fetch(url + queryParams, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(formData),
    });

    if (!res.ok) {
      throw new Error("Failed to save marriage");
    }

    setRefreshKey(prev => prev + 1);
  };

  // Convert Marriage to MarriageFormData for editing
  const formInitialData = editingMarriage ? {
    husband_id: editingMarriage.husband.id,
    wife_id: editingMarriage.wife.id,
    marriage_date: editingMarriage.marriage_date,
  } : null;

  const tableColumns = React.useMemo(() => columns({ onEdit: handleEdit }), [handleEdit]);

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold">Marriages</h1>
        <Button onClick={handleCreate}>
          <Plus className="mr-2 h-4 w-4" /> Add Marriage
        </Button>
      </div>
      <DataTable columns={tableColumns} data={data} />
      <MarriageForm
        open={marriageFormOpen}
        onOpenChange={setMarriageFormOpen}
        onSubmit={handleSubmit}
        initialData={formInitialData}
        isEditing={isEditing}
        members={members}
      />
    </div>
  );
}