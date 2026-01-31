"use client";

import { useState } from "react";
import { DatePicker } from "./calendar";
import { Button } from "@/components/ui/button";

export function Download() {
  const [date1, setDate1] = useState<Date>(new Date());
  const [date2, setDate2] = useState<Date>(new Date());
  const [fileURL, setFileURL] = useState<string | null>(null);

  async function submitDateRange(e: React.ChangeEvent<HTMLFormElement>) {
    e.preventDefault();
    const res = await fetch(
      `${process.env.NEXT_PUBLIC_API_URL}/downloads/download_ppt`,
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
