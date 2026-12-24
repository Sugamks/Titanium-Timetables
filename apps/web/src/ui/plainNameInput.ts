import type { ChangeEvent, ClipboardEvent, CompositionEvent, FormEvent, KeyboardEvent } from "react";
import { filterPlainName, hasInvalidPlainChars } from "./plainName";

function normalizePlainName(raw: string, upper: boolean): string {
  const filtered = filterPlainName(raw);
  return upper ? filtered.toUpperCase() : filtered;
}

function insertPlainName(current: string, start: number, end: number, incoming: string, upper: boolean): string {
  return normalizePlainName(current.slice(0, start) + incoming + current.slice(end), upper);
}

export function plainNameInputProps(
  value: string,
  setValue: (next: string) => void,
  opts?: { upper?: boolean },
) {
  const upper = Boolean(opts?.upper);

  return {
    onKeyDown: (e: KeyboardEvent<HTMLInputElement>) => {
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      if (e.key.length === 1 && hasInvalidPlainChars(e.key)) e.preventDefault();
    },
    onBeforeInput: (e: FormEvent<HTMLInputElement>) => {
      const data = (e.nativeEvent as InputEvent).data;
      if (data && hasInvalidPlainChars(data)) e.preventDefault();
    },
    onPaste: (e: ClipboardEvent<HTMLInputElement>) => {
      const pasted = e.clipboardData.getData("text");
      if (!hasInvalidPlainChars(pasted)) return;
      e.preventDefault();
      const el = e.currentTarget;
      const start = el.selectionStart ?? value.length;
      const end = el.selectionEnd ?? value.length;
      setValue(insertPlainName(value, start, end, pasted, upper));
    },
    onChange: (e: ChangeEvent<HTMLInputElement>) => {
      setValue(normalizePlainName(e.target.value, upper));
    },
    onCompositionEnd: (e: CompositionEvent<HTMLInputElement>) => {
      setValue(normalizePlainName(e.currentTarget.value, upper));
    },
  };
}
