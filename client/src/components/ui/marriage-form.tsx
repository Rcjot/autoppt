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

interface MemberOption {
  id: number;
  first_name: string;
  last_name: string;
}

interface MarriageFormProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onSubmit: (data: MarriageFormData) => Promise<void>;
  initialData?: MarriageFormData | null;
  isEditing?: boolean;
  members: MemberOption[];
}

interface MarriageFormData {
  husband_id: number;
  wife_id: number;
  marriage_date: string;
}

export function MarriageForm({
  open,
  onOpenChange,
  onSubmit,
  initialData = null,
  isEditing = false,
  members = [],
}: MarriageFormProps) {
  const [formData, setFormData] = React.useState<MarriageFormData>({
    husband_id: initialData?.husband_id || 0,
    wife_id: initialData?.wife_id || 0,
    marriage_date: initialData?.marriage_date || "",
  });

  const [errors, setErrors] = React.useState<Partial<Record<keyof MarriageFormData, string>>>({});
  const [submitting, setSubmitting] = React.useState(false);

  React.useEffect(() => {
    if (initialData) {
      setFormData({
        husband_id: initialData.husband_id || 0,
        wife_id: initialData.wife_id || 0,
        marriage_date: initialData.marriage_date || "",
      });
    } else {
      setFormData({
        husband_id: 0,
        wife_id: 0,
        marriage_date: "",
      });
    }
  }, [initialData, open]);

  const validate = (): boolean => {
    const newErrors: Partial<Record<keyof MarriageFormData, string>> = {};
    if (!formData.husband_id) newErrors.husband_id = "Husband is required";
    if (!formData.wife_id) newErrors.wife_id = "Wife is required";
    if (formData.husband_id && formData.wife_id && formData.husband_id === formData.wife_id) {
      newErrors.wife_id = "Husband and wife must be different";
    }
    if (!formData.marriage_date) newErrors.marriage_date = "Marriage date is required";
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
      setFormData(prev => ({ ...prev, [name]: Number(value) || value }));
    }
    if (errors[name as keyof MarriageFormData]) {
      setErrors(prev => ({ ...prev, [name]: undefined }));
    }
  };

  const husbandOptions = members.filter(m => m.id !== formData.wife_id || formData.wife_id === 0);
  const wifeOptions = members.filter(m => m.id !== formData.husband_id || formData.husband_id === 0);

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[425px]">
        <form onSubmit={handleSubmit}>
          <DialogHeader>
            <DialogTitle>{isEditing ? "Edit Marriage" : "Create Marriage"}</DialogTitle>
            <DialogDescription>
              {isEditing ? "Update the marriage details below." : "Fill in the details to create a new marriage."}
            </DialogDescription>
          </DialogHeader>
          <div className="grid gap-4 py-4">
            <div className="space-y-1.5">
              <Label htmlFor="husband_id">Husband</Label>
              <Select
                name="husband_id"
                value={formData.husband_id.toString()}
                onValueChange={(value) => setFormData(prev => ({ ...prev, husband_id: Number(value) }))}
              >
                <SelectTrigger>
                  <SelectValue placeholder="Select husband" />
                </SelectTrigger>
                <SelectContent>
                  {husbandOptions.map((member) => (
                    <SelectItem key={member.id} value={member.id.toString()}>
                      {member.first_name} {member.last_name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
              {errors.husband_id && <p className="text-sm text-red-500">{errors.husband_id}</p>}
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="wife_id">Wife</Label>
              <Select
                name="wife_id"
                value={formData.wife_id.toString()}
                onValueChange={(value) => setFormData(prev => ({ ...prev, wife_id: Number(value) }))}
              >
                <SelectTrigger>
                  <SelectValue placeholder="Select wife" />
                </SelectTrigger>
                <SelectContent>
                  {wifeOptions.map((member) => (
                    <SelectItem key={member.id} value={member.id.toString()}>
                      {member.first_name} {member.last_name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
              {errors.wife_id && <p className="text-sm text-red-500">{errors.wife_id}</p>}
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="marriage_date">Marriage Date</Label>
              <Input
                id="marriage_date"
                name="marriage_date"
                type="date"
                value={formData.marriage_date}
                onChange={handleChange}
                className={errors.marriage_date ? "border-red-500" : ""}
              />
              {errors.marriage_date && <p className="text-sm text-red-500">{errors.marriage_date}</p>}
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