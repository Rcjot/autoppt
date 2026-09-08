"use client";

import * as React from "react";
import { ColumnDef } from "@tanstack/react-table";
import { MoreHorizontal } from "lucide-react";

import { Button } from "@/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";

import { ArrowUpDown } from "lucide-react";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
  DialogFooter,
} from "@/components/ui/dialog";

export type Marriage = {
  marriage_date: string;
  husband: {
    id: number;
    first_name: string;
    last_name: string;
  };
  wife: {
    id: number;
    first_name: string;
    last_name: string;
  };
};

interface MarriageColumnsProps {
  onEdit: (marriage: Marriage) => void;
}

// Action cell component extracted to fix useState in cell function
function MarriageActionsCell({ marriage, onEdit }: { marriage: Marriage; onEdit: (marriage: Marriage) => void }) {
  const [open, setOpen] = React.useState(false);

  const handleDelete = async () => {
    const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/marriages?husband_id=${marriage.husband.id}&wife_id=${marriage.wife.id}`, {
      method: "DELETE",
    });
    if (res.ok) {
      window.location.reload();
    }
    setOpen(false);
  };

  return (
    <>
      <DropdownMenu>
        <DropdownMenuTrigger asChild>
          <Button variant="ghost" className="h-8 w-8 p-0">
            <span className="sr-only">Open menu</span>
            <MoreHorizontal className="h-4 w-4" />
          </Button>
        </DropdownMenuTrigger>
        <DropdownMenuContent align="end">
          <DropdownMenuLabel>Actions</DropdownMenuLabel>
          <DropdownMenuSeparator />
          <DropdownMenuItem onClick={() => onEdit(marriage)}>
            Edit
          </DropdownMenuItem>
          <DropdownMenuItem onClick={() => setOpen(true)}>Delete</DropdownMenuItem>
        </DropdownMenuContent>
      </DropdownMenu>

      <Dialog open={open} onOpenChange={setOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Are you sure?</DialogTitle>
            <DialogDescription>
              This will permanently delete the marriage between {marriage.husband.first_name} {marriage.husband.last_name} and {marriage.wife.first_name} {marriage.wife.last_name}. This action cannot be undone.
            </DialogDescription>
          </DialogHeader>
          <DialogFooter>
            <Button variant="outline" onClick={() => setOpen(false)}>
              Cancel
            </Button>
            <Button variant="destructive" onClick={handleDelete}>
              Delete
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </>
  );
}

export const columns = ({ onEdit }: MarriageColumnsProps): ColumnDef<Marriage>[] => [
  {
    accessorKey: "marriage_date",
    header: ({ column }) => {
      return (
        <Button
          variant="ghost"
          onClick={() => column.toggleSorting(column.getIsSorted() === "asc")}
        >
          Anniversary Date
          <ArrowUpDown className="ml-2 h-4 w-4" />
        </Button>
      );
    },
    cell: ({ row }) => {
      return row.getValue("marriage_date");
    },
  },
  {
    id: "husband",
    header: "Husband",
    cell: ({ row }) => {
      const marriage = row.original;
      return `${marriage.husband.first_name} ${marriage.husband.last_name}`;
    },
  },
  {
    id: "wife",
    header: "Wife",
    cell: ({ row }) => {
      const marriage = row.original;
      return `${marriage.wife.first_name} ${marriage.wife.last_name}`;
    },
  },
  {
    id: "actions",
    cell: ({ row }) => {
      const marriage = row.original;
      return <MarriageActionsCell marriage={marriage} onEdit={onEdit} />;
    },
  },
];