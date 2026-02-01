"use client";

import { useState } from "react";
import { DatePicker } from "./calendar";
import { Button } from "@/components/ui/button";
import { Field, FieldLabel } from "@/components/ui/field";
import { Input } from "@/components/ui/input";
import { DownloadIcon } from "lucide-react";

function formatdate(date: Date | null) {
  return date
    ? date
        .toLocaleDateString("en-US", {
          month: "2-digit",
          day: "2-digit",
        })
        .replace("/", "-")
    : "";
}

function formatDateSubmit(yourDate: Date) {
  const offset = yourDate.getTimezoneOffset();
  yourDate = new Date(yourDate.getTime() - offset * 60 * 1000);
  return yourDate.toISOString().split("T")[0];
}

export function Download() {
  const today = new Date();
  const sunday = new Date(today);
  sunday.setDate(today.getDate() - today.getDay() + 7);

  const saturday = new Date(sunday);
  saturday.setDate(sunday.getDate() + 6);

  const [date1, setDate1] = useState<Date>(sunday);
  const [date2, setDate2] = useState<Date>(saturday);
  const [submittedDate1, setSubmittedDate1] = useState<Date | null>(null);
  const [submittedDate2, setSubmittedDate2] = useState<Date | null>(null);

  const [fileURL, setFileURL] = useState<string | null>(null);

  const [error, setError] = useState<string>("");

  const [loading, setLoading] = useState(false);

  const [flowerSponsor, setFlowerSponsor] = useState<string>("");

  function setDefault() {
    setDate1(sunday);
    setDate2(saturday);
  }

  async function submitDateRange(e: React.ChangeEvent<HTMLFormElement>) {
    setLoading(true);
    if (fileURL) {
      window.URL.revokeObjectURL(fileURL);
    }
    setFileURL(null);
    setError("");
    e.preventDefault();
    if (date1 >= date2) {
      setError("invalid range");
      setLoading(false);
      return;
    }

    const res = await fetch(
      `${process.env.NEXT_PUBLIC_API_URL}/downloads/download_ppt?date1=${formatDateSubmit(date1)}&date2=${formatDateSubmit(date2)}&flower_sponsor=${flowerSponsor}`,
      {
        cache: "no-store",
      },
    );

    if (!res.ok) throw new Error("failed to download file");

    const blob = await res.blob();
    const url = window.URL.createObjectURL(blob);
    setFileURL(url);
    setSubmittedDate1(date1);
    setSubmittedDate2(date2);
    setLoading(false);
  }

  const sdate1 = formatdate(submittedDate1);
  const sdate2 = formatdate(submittedDate2);

  return (
    <>
      <form onSubmit={submitDateRange} className="flex flex-col gap-2 w-fit">
        <h1>Announcement Ppt</h1>
        <div className="flex gap-3">
          <DatePicker date={date1} setDate={setDate1} />

          <DatePicker date={date2} setDate={setDate2} />
        </div>
        <Button
          type="button"
          size="xs"
          className="w-fit cursor-pointer"
          variant="outline"
          onClick={setDefault}
        >
          set dates for next week
        </Button>

        <span className="text-red-800">{error}</span>
        <Field>
          <FieldLabel htmlFor="input-field-username">Flower Sponsor</FieldLabel>
          <Input
            id="flower-sponsor"
            type="text"
            placeholder="flower sponsor"
            value={flowerSponsor}
            onChange={(e) => setFlowerSponsor(e.target.value)}
            className="max-w-fit"
            required
          />
        </Field>
        <Button className="w-fit mt-5 cursor-pointer ">
          {!loading ? "Generate Ppt" : "Generating..."}
        </Button>
      </form>
      {/* {fileURL && <a href={fileURL}>Download File</a>} */}
      {fileURL && (
        <Button
          asChild
          variant="default"
          size="sm"
          className="w-fit bg-amber-800 hover:bg-amber-600"
        >
          <a
            href={fileURL}
            download={`${sdate1}_${sdate2}`}
            className="flex items-center mt-3 gap-2"
          >
            <DownloadIcon className="w-4 h-4" />
            {sdate1}_{sdate2}.pptx
          </a>
        </Button>
      )}
    </>
  );
}
