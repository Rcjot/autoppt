"use client";

import { useState, useEffect, useMemo } from "react";
import {
  Table,
  TableHeader,
  TableBody,
  TableRow,
  TableHead,
  TableCell,
} from "@/components/ui/table";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  DownloadIcon,
  UploadIcon,
  SaveIcon,
  XIcon,
  AlertCircleIcon,
  CalendarIcon,
} from "lucide-react";

export interface SponsorWeek {
  week: number;
  sunday: string; // ISO date "YYYY-MM-DD"
  month: string;
  label: string; // e.g., "Jan 5 - Jan 11"
  sponsor: string;
}

interface FlowerSponsorEditorProps {
  year: number;
  initialSponsors?: SponsorWeek[];
  onChange: (sponsors: SponsorWeek[]) => void;
}

function formatMonth(monthIndex: number): string {
  return new Date(2000, monthIndex, 1).toLocaleString("default", {
    month: "long",
  });
}

function getWeekLabel(weekStart: Date, weekEnd: Date): string {
  const dayStart = weekStart.getDate();
  const dayEnd = weekEnd.getDate();
  const monthStart = weekStart.toLocaleString("default", { month: "short" });
  const monthEnd = weekEnd.toLocaleString("default", { month: "short" });

  if (weekStart.getMonth() === weekEnd.getMonth()) {
    return `${monthStart} ${dayStart} - ${dayEnd}`;
  }
  return `${monthStart} ${dayStart} - ${monthEnd} ${dayEnd}`;
}

function generateYearWeeks(
  year: number,
): { weekStart: Date; weekEnd: Date; nextSunday: Date }[] {
  const weeks: { weekStart: Date; weekEnd: Date; nextSunday: Date }[] = [];
  let current = new Date(year, 0, 1); // Jan 1

  while (current.getFullYear() === year) {
    // Find next Saturday (week end)
    const daysToSaturday = (6 - current.getDay()) % 7; // Sun=0, Sat=6
    const weekEnd = new Date(current);
    weekEnd.setDate(current.getDate() + daysToSaturday);

    // Clamp to end of year
    if (weekEnd.getFullYear() > year) {
      weekEnd.setFullYear(year, 11, 31);
    }

    // Find NEXT Sunday after the announcement week (week_end + 1 day)
    const nextSunday = new Date(weekEnd);
    nextSunday.setDate(weekEnd.getDate() + 1);

    weeks.push({ weekStart: new Date(current), weekEnd, nextSunday });
    current = new Date(weekEnd);
    current.setDate(weekEnd.getDate() + 1);
  }

  return weeks;
}

function formatLocalDate(date: Date): string {
  const y = date.getFullYear();
  const m = String(date.getMonth() + 1).padStart(2, "0");
  const d = String(date.getDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
}

function getDefaultSponsors(year: number): SponsorWeek[] {
  const weeks = generateYearWeeks(year);
  return weeks.map((w, i) => ({
    week: i + 1,
    sunday: formatLocalDate(w.nextSunday),
    month: formatMonth(w.nextSunday.getMonth()),
    label: getWeekLabel(w.weekStart, w.weekEnd),
    sponsor: "",
  }));
}

export function FlowerSponsorEditor({
  year,
  initialSponsors,
  onChange,
}: FlowerSponsorEditorProps) {
  const [sponsors, setSponsors] = useState<SponsorWeek[]>(() => {
    if (initialSponsors && initialSponsors.length > 0) {
      return initialSponsors;
    }
    return getDefaultSponsors(year);
  });
  const [showJson, setShowJson] = useState(false);
  const [jsonText, setJsonText] = useState("");
  const [jsonError, setJsonError] = useState<string | null>(null);
  const [editingWeek, setEditingWeek] = useState<number | null>(null);
  const [editValue, setEditValue] = useState("");

  // Update sponsors when year changes
  useEffect(() => {
    if (!initialSponsors || initialSponsors.length === 0) {
      setSponsors(getDefaultSponsors(year));
    }
  }, [year, initialSponsors]);

  // Sync to parent
  useEffect(() => {
    onChange(sponsors);
  }, [sponsors, onChange]);

  // Generate JSON for export
  const exportJson = useMemo(() => {
    return JSON.stringify(
      {
        year,
        sponsors: sponsors.map((s) => ({
          sunday: s.sunday,
          sponsor: s.sponsor,
        })),
      },
      null,
      2,
    );
  }, [year, sponsors]);

  // Handle JSON import
  const handleJsonImport = () => {
    try {
      const parsed = JSON.parse(jsonText);
      if (!parsed.year || !Array.isArray(parsed.sponsors)) {
        throw new Error("Invalid format: expected { year, sponsors: [] }");
      }
      if (parsed.year !== year) {
        throw new Error(`Year mismatch: expected ${year}, got ${parsed.year}`);
      }

      const sponsorMap = new Map<string, string>(
        parsed.sponsors.map((s: { sunday: string; sponsor: string }) => [
          s.sunday,
          s.sponsor,
        ]),
      );
      const updated = sponsors.map((s) => ({
        ...s,
        sponsor: sponsorMap.get(s.sunday) || "",
      }));
      setSponsors(updated);
      setJsonError(null);
      setShowJson(false);
    } catch (e) {
      setJsonError(e instanceof Error ? e.message : "Invalid JSON");
    }
  };

  // Handle cell edit start
  const handleEditStart = (week: number, currentValue: string) => {
    setEditingWeek(week);
    setEditValue(currentValue);
  };

  // Handle cell edit save
  const handleEditSave = (week: number) => {
    setSponsors((prev) =>
      prev.map((s, i) => (i + 1 === week ? { ...s, sponsor: editValue } : s)),
    );
    setEditingWeek(null);
  };

  // Handle cell edit cancel
  const handleEditCancel = () => {
    setEditingWeek(null);
  };

  // Handle paste (for bulk paste from Excel)
  const handlePaste = (
    e: React.ClipboardEvent<HTMLDivElement>,
    startWeek: number,
  ) => {
    e.preventDefault();
    const text = e.clipboardData.getData("text");
    const lines = text.trim().split("\n");

    setSponsors((prev) => {
      const next = [...prev];
      lines.forEach((line, i) => {
        const weekIndex = startWeek - 1 + i;
        if (weekIndex < next.length) {
          // Split by tabs (Excel paste) or just use whole line
          const value = line.split("\t")[0]?.trim() || line.trim();
          next[weekIndex] = { ...next[weekIndex], sponsor: value };
        }
      });
      return next;
    });
  };

  const handleKeyDown = (
    e: React.KeyboardEvent<HTMLInputElement>,
    week: number,
  ) => {
    if (e.key === "Enter") {
      handleEditSave(week);
    } else if (e.key === "Escape") {
      handleEditCancel();
    }
  };

  return (
    <div className="space-y-4">
      {/* Toolbar */}
      <div className="flex flex-wrap items-center gap-3">
        <Label className="font-medium text-sm">
          Flower Sponsors for {year}
        </Label>

        <Button
          variant="outline"
          type="button"
          size="sm"
          onClick={() => {
            setJsonText(exportJson);
            setShowJson(true);
          }}
          className="gap-1"
        >
          <DownloadIcon className="w-4 h-4" />
          Export JSON
        </Button>

        <Button
          type="button"
          variant="outline"
          size="sm"
          onClick={() => setShowJson(true)}
          className="gap-1"
        >
          <UploadIcon className="w-4 h-4" />
          Import JSON
        </Button>

        <Button
          type="button"
          variant="outline"
          size="sm"
          onClick={() => {
            const blob = new Blob([exportJson], { type: "application/json" });
            const url = URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = url;
            a.download = `flower-sponsors-${year}.json`;
            a.click();
            URL.revokeObjectURL(url);
          }}
          className="gap-1"
        >
          <SaveIcon className="w-4 h-4" />
          Save File
        </Button>
      </div>

      {/* JSON Modal */}
      {showJson && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full max-h-[80vh] flex flex-col">
            <div className="flex items-center justify-between p-4 border-b">
              <h3 className="text-lg font-semibold">Import / Export JSON</h3>
              <Button
                type="button"
                variant="ghost"
                size="icon"
                onClick={() => setShowJson(false)}
              >
                <XIcon className="w-4 h-4" />
              </Button>
            </div>
            <div className="p-4 space-y-4 overflow-y-auto flex-1">
              <div>
                <Label className="block text-sm font-medium mb-1">
                  JSON Data (array of objects with sunday and sponsor fields)
                </Label>
                <Textarea
                  value={jsonText}
                  onChange={(e) => setJsonText(e.target.value)}
                  rows={15}
                  className="font-mono text-xs"
                  placeholder='{ "year": 2025, "sponsors": [{ "sunday": "2025-01-05", "sponsor": "John & Mary" }, ...] }'
                />
                {jsonError && (
                  <p className="text-red-500 text-sm flex items-center gap-1 mt-1">
                    <AlertCircleIcon className="w-4 h-4" />
                    {jsonError}
                  </p>
                )}
              </div>
              <div className="flex gap-2 justify-end pt-2 border-t">
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => setShowJson(false)}
                >
                  Cancel
                </Button>
                <Button
                  type="button"
                  onClick={handleJsonImport}
                  disabled={!jsonText.trim()}
                >
                  Import
                </Button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Table */}
      <div className="relative overflow-x-auto rounded-lg border">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead className="w-12 text-center">Week</TableHead>
              <TableHead className="w-32 text-center">Next Sunday</TableHead>
              <TableHead className="w-32">Month</TableHead>
              <TableHead className="w-48">Week Range</TableHead>
              <TableHead>Sponsor Name</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {sponsors.map((s) => (
              <TableRow key={s.week}>
                <TableCell className="text-center text-muted-foreground font-mono text-sm">
                  {s.week}
                </TableCell>
                <TableCell className="text-center font-mono text-sm">
                  <CalendarIcon className="w-4 h-4 inline mr-1 text-muted-foreground" />
                  {(() => {
                    // Safely parse "YYYY-MM-DD" into a local date object
                    const [y, m, d] = s.sunday.split("-").map(Number);
                    return new Date(y, m - 1, d).toLocaleDateString("en-US", {
                      month: "short",
                      day: "numeric",
                    });
                  })()}
                </TableCell>
                <TableCell className="text-sm text-muted-foreground">
                  {s.month}
                </TableCell>
                <TableCell className="text-sm font-mono">{s.label}</TableCell>
                <TableCell className="p-1">
                  {editingWeek === s.week ? (
                    <Input
                      value={editValue}
                      onChange={(e) => setEditValue(e.target.value)}
                      onBlur={() => handleEditSave(s.week)}
                      onKeyDown={(e) => handleKeyDown(e, s.week)}
                      autoFocus
                      className="text-sm h-8"
                      placeholder="Enter sponsor name"
                    />
                  ) : (
                    <div
                      className="h-8 px-2 flex items-center cursor-text hover:bg-muted rounded"
                      onClick={() => handleEditStart(s.week, s.sponsor)}
                      onPaste={(e) => handlePaste(e, s.week)}
                    >
                      {s.sponsor || (
                        <span className="text-muted-foreground text-sm italic">
                          Click to edit / Paste from Excel
                        </span>
                      )}
                    </div>
                  )}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>

        {/* Sticky hint at bottom */}
        <div className="px-4 py-2 bg-muted/50 border-t text-xs text-muted-foreground">
          💡 Tip: Copy a column from Excel/Google Sheets → click any Sponsor
          cell → Paste (Ctrl+V) to fill multiple weeks at once
        </div>
      </div>

      {/* Summary */}
      <div className="flex items-center gap-4 text-sm text-muted-foreground">
        <span>
          {sponsors.filter((s) => s.sponsor.trim()).length} / {sponsors.length}{" "}
          weeks assigned
        </span>
        {sponsors.some((s) => !s.sponsor.trim()) && (
          <span className="text-amber-600 flex items-center gap-1">
            <AlertCircleIcon className="w-3 h-3" />
            Some weeks empty — will show &quot;TBD&quot; in PPT
          </span>
        )}
      </div>
    </div>
  );
}
