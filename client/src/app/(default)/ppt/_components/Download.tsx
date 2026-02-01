"use client";

import { useState } from "react";
import { DatePicker } from "./calendar";
import { Button } from "@/components/ui/button";

export function Download() {
  const today = new Date();
  const sunday = new Date(today);
  sunday.setDate(today.getDate() - today.getDay() + 7);

  const saturday = new Date(sunday);
  saturday.setDate(sunday.getDate() + 6);

  const [date1, setDate1] = useState<Date>(sunday);
  const [date2, setDate2] = useState<Date>(saturday);

  const [fileURL, setFileURL] = useState<string | null>(null);

  async function submitDateRange(e: React.ChangeEvent<HTMLFormElement>) {
    e.preventDefault();
    const res = await fetch(
      `${process.env.NEXT_PUBLIC_API_URL}/downloads/download_ppt?date1=${date1.toISOString().slice(0, 10)}&date2=${date2.toISOString().slice(0, 10)}`,
      {
        cache: "no-store",
      },
    );

    if (!res.ok) throw new Error("failed to download file");

    const blob = await res.blob();
    const url = window.URL.createObjectURL(blob);
    setFileURL(url);
  }

  return (
    <>
      <form onSubmit={submitDateRange} className="flex flex-col gap-2 w-fit">
        <DatePicker date={date1} setDate={setDate1} />

        <DatePicker date={date2} setDate={setDate2} />

        <Button>Generate Ppt</Button>
      </form>
      {fileURL && <a href={fileURL}>Download File</a>}
    </>
  );
}
