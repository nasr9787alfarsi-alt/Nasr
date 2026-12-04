"use client";
import { useLocations } from "@/lib/queries";
import { Select } from "./ui";

export function LocationSelect({ value, onChange, allowEmpty = true, emptyLabel = "— No location —", exclude, onlyIds, id }: {
  value: string | null | undefined; onChange: (v: string | null) => void; allowEmpty?: boolean; emptyLabel?: string;
  exclude?: (string | null)[]; onlyIds?: (string | null)[]; id?: string;
}) {
  const { data = [] } = useLocations();
  const rows = data.filter((l) => !exclude?.includes(l.id) && (!onlyIds || onlyIds.includes(l.id)));
  return (
    <Select id={id} value={value ?? ""} onChange={(e) => onChange(e.target.value || null)}>
      {allowEmpty && <option value="">{emptyLabel}</option>}
      {rows.map((l) => (
        <option key={l.id} value={l.id}>{"  ".repeat(l.depth)}{l.path}</option>
      ))}
    </Select>
  );
}
