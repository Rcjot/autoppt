"use client";

import * as React from "react";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
  DialogFooter,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";

interface MemberFormProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onSubmit: (data: MemberFormData) => Promise<void>;
  initialData?: MemberFormData | null;
  isEditing?: boolean;
}

interface MemberFormData {
  first_name: string;
  last_name: string;
  birthdate: string;
  sex: "male" | "female";
  include_birthday: boolean;
}

export function MemberForm({
  open,
  onOpenChange,
  onSubmit,
  initialData = null,
  isEditing = false,
}: MemberFormProps) {
  const [formData, setFormData] = React.useState<MemberFormData>({
    first_name: initialData?.first_name || "",
    last_name: initialData?.last_name || "",
    birthdate: initialData?.birthdate || "",
    sex: initialData?.sex || "male",
    include_birthday: initialData?.include_birthday ?? true,
  });

  const [errors, setErrors] = React.useState<Partial<MemberFormData>>({});
  const [submitting, setSubmitting] = React.useState(false);

  React.useEffect(() => {
    if (initialData) {
      setFormData({
        first_name: initialData.first_name || "",
        last_name: initialData.last_name || "",
        birthdate: initialData.birthdate || "",
        sex: initialData.sex || "male",
        include_birthday: initialData.include_birthday ?? true,
      });
    } else {
      setFormData({
        first_name: "",
        last_name: "",
        birthdate: "",
        sex: "male",
        include_birthday: true,
      });
    }
  }, [initialData, open]);

  const validate = (): boolean => {
    const newErrors: Partial<MemberFormData> = {};
    if (!formData.first_name.trim()) newErrors.first_name = "First name is required";
    if (!formData.last_name.trim()) newErrors.last_name = "Last name is required";
    if (!formData.birthdate) newErrors.birthdate = "Birthdate is required";
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!validate()) return;

    setSubmitting(true);
    try {
      await onSubmit(formData);
      onOpenChange(false);
    } catch (error) {
      console.error("Error submitting form:", error);
    } finally {
      setSubmitting(false);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value, type } = e.target;
    if (type === "checkbox") {
      setFormData(prev => ({ ...prev, [name]: (e.target as HTMLInputElement).checked }));
    } else {
      setFormData(prev => ({ ...prev, [name]: value }));
    }
    if (errors[name as keyof MemberFormData]) {
      setErrors(prev => ({ ...prev, [name]: undefined }));
    }
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[425px]">
        <form onSubmit={handleSubmit}>
          <DialogHeader>
            <DialogTitle>{isEditing ? "Edit Member" : "Create Member"}</DialogTitle>
            <DialogDescription>
              {isEditing ? "Update the member details below." : "Fill in the details to create a new member."}
            </DialogDescription>
          </DialogHeader>
          <div className="grid gap-4 py-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <Label htmlFor="first_name">First Name</Label>
                <Input
                  id="first_name"
                  name="first_name"
                  value={formData.first_name}
                  onChange={handleChange}
                  placeholder="John"
                  className={errors.first_name ? "border-red-500" : ""}
                />
                {errors.first_name && <p className="text-sm text-red-500">{errors.first_name}</p>}
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="last_name">Last Name</Label>
                <Input
                  id="last_name"
                  name="last_name"
                  value={formData.last_name}
                  onChange={handleChange}
                  placeholder="Doe"
                  className={errors.last_name ? "border-red-500" : ""}
                />
                {errors.last_name && <p className="text-sm text-red-500">{errors.last_name}</p>}
              </div>
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="birthdate">Birthdate</Label>
              <Input
                id="birthdate"
                name="birthdate"
                type="date"
                value={formData.birthdate}
                onChange={handleChange}
                className={errors.birthdate ? "border-red-500" : ""}
              />
              {errors.birthdate && <p className="text-sm text-red-500">{errors.birthdate}</p>}
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="sex">Sex</Label>
              <Select
                name="sex"
                value={formData.sex}
                onValueChange={(value) => setFormData(prev => ({ ...prev, sex: value as "male" | "female" }))}
              >
                <SelectTrigger>
                  <SelectValue placeholder="Select sex" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="male">Male</SelectItem>
                  <SelectItem value="female">Female</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="flex items-center space-x-2">
              <Input
                id="include_birthday"
                name="include_birthday"
                type="checkbox"
                checked={formData.include_birthday}
                onChange={handleChange}
              />
              <Label htmlFor="include_birthday">Include in Birthday Slides</Label>
            </div>
          </div>
          <DialogFooter>
            <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
              Cancel
            </Button>
            <Button type="submit" disabled={submitting}>
              {submitting ? "Saving..." : isEditing ? "Update" : "Create"}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}