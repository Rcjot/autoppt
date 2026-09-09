"use client";

import { useState } from "react";
import { DatePicker } from "./calendar";
import { Button } from "@/components/ui/button";
import { Field, FieldLabel } from "@/components/ui/field";
import { Input } from "@/components/ui/input";
import { DownloadIcon, Calendar, CalendarDays } from "lucide-react";
import { FlowerSponsorEditor, SponsorWeek } from "./FlowerSponsorEditor";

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
  const [submittedYear, setSubmittedYear] = useState<number | null>(null);

  const [fileURL, setFileURL] = useState<string | null>(null);

  const [error, setError] = useState<string>("");

  const [loading, setLoading] = useState(false);

  const [flowerSponsor, setFlowerSponsor] = useState<string>("");
  
  // Mode: "weekly" or "yearly"
  const [mode, setMode] = useState<"weekly" | "yearly">("weekly");
  
  // Year selector for yearly mode
  const [year, setYear] = useState<number>(today.getFullYear());
  
  // Yearly sponsors state
  const [yearlySponsors, setYearlySponsors] = useState<SponsorWeek[]>([]);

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
    
    if (mode === "weekly") {
      if (date1 >= date2) {
        setError("invalid range");
        setLoading(false);
        return;
      }
    }

    let endpoint: string;
    let downloadFilename: string;
    
    if (mode === "weekly") {
      endpoint = `${process.env.NEXT_PUBLIC_API_URL}/downloads/download_ppt?date1=${formatDateSubmit(date1)}&date2=${formatDateSubmit(date2)}&flower_sponsor=${flowerSponsor}`;
      downloadFilename = `${formatdate(date1)}_${formatdate(date2)}`;
      setSubmittedDate1(date1);
      setSubmittedDate2(date2);
    } else {
      // Use POST with JSON body for yearly mode
      endpoint = `${process.env.NEXT_PUBLIC_API_URL}/downloads/download_yearly_ppt`;
      downloadFilename = `yearly_${year}`;
      setSubmittedYear(year);
      
      const response = await fetch(endpoint, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          year,
          sponsors: yearlySponsors.map(s => ({ sunday: s.sunday, sponsor: s.sponsor })),
        }),
        cache: "no-store",
      });

      if (!response.ok) throw new Error("failed to download file");

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      setFileURL(url);
      setLoading(false);
      return;
    }

    const res = await fetch(endpoint, {
      cache: "no-store",
    });

    if (!res.ok) throw new Error("failed to download file");

    const blob = await res.blob();
    const url = window.URL.createObjectURL(blob);
    setFileURL(url);
    setLoading(false);
  }

  const sdate1 = formatdate(submittedDate1);
  const sdate2 = formatdate(submittedDate2);

  return (
    <>
      <form onSubmit={submitDateRange} className="flex flex-col gap-2 w-fit">
        <div className="flex items-center gap-4">
          <h1>Announcement Ppt</h1>
          {/* Mode Toggle */}
          <div className="flex gap-2 bg-gray-100 rounded-lg p-1">
            <button
              type="button"
              onClick={() => setMode("weekly")}
              className={`px-3 py-1 text-sm rounded-md transition-colors ${
                mode === "weekly"
                  ? "bg-white shadow-sm text-gray-900"
                  : "text-gray-600 hover:text-gray-900"
              }`}
            >
              <CalendarDays className="w-4 h-4 inline mr-1" />
              Weekly
            </button>
            <button
              type="button"
              onClick={() => setMode("yearly")}
              className={`px-3 py-1 text-sm rounded-md transition-colors ${
                mode === "yearly"
                  ? "bg-white shadow-sm text-gray-900"
                  : "text-gray-600 hover:text-gray-900"
              }`}
            >
              <Calendar className="w-4 h-4 inline mr-1" />
              Yearly
            </button>
          </div>
        </div>

        {mode === "weekly" ? (
          <>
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
          </>
        ) : (
          <>
            <Field>
              <FieldLabel htmlFor="year-input">Year</FieldLabel>
              <Input
                id="year-input"
                type="number"
                placeholder="Enter year (e.g., 2025)"
                value={year}
                onChange={(e) => setYear(parseInt(e.target.value) || today.getFullYear())}
                className="max-w-fit w-[150px]"
                required
                min={2020}
                max={2030}
              />
            </Field>
          </>
        )}

        <span className="text-red-800">{error}</span>
        
        {mode === "weekly" ? (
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
        ) : (
          <FlowerSponsorEditor
            year={year}
            initialSponsors={yearlySponsors.length > 0 ? yearlySponsors : undefined}
            onChange={setYearlySponsors}
          />
        )}
        
        <Button className="w-fit mt-5 cursor-pointer " type="submit">
          {!loading ? "Generate Ppt" : "Generating..."}
        </Button>
      </form>
      {fileURL && (
        <Button
          asChild
          variant="default"
          size="sm"
          className="w-fit bg-amber-800 hover:bg-amber-600"
        >
          <a
            href={fileURL}
            download={
              mode === "weekly"
                ? `${sdate1}_${sdate2}`
                : `yearly_${submittedYear}`
            }
            className="flex items-center mt-3 gap-2"
          >
            <DownloadIcon className="w-4 h-4" />
            {mode === "weekly" ? `${sdate1}_${sdate2}.pptx` : `yearly_${submittedYear}.pptx`}
          </a>
        </Button>
      )}
    </>
  );
}
