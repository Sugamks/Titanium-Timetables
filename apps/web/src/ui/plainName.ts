const ALLOWED_PUNCT = new Set([" ", "-", "'", "."]);

export function isPlainChar(ch: string): boolean {
  if (ALLOWED_PUNCT.has(ch)) return true;
  return /\p{L}|\p{N}/u.test(ch);
}

export function hasInvalidPlainChars(value: string): boolean {
  return [...value].some((ch) => !isPlainChar(ch));
}

export function isPlainName(value: string): boolean {
  const text = value.trim();
  if (!text) return false;
  return [...text].every(isPlainChar);
}

export function filterPlainName(value: string): string {
  return [...value].filter(isPlainChar).join("");
}

export function plainNameError(value: string, label = "Name"): string {
  const text = value.trim();
  if (!text) return `${label} is required.`;
  if (!isPlainName(text)) {
    return `${label} can use letters, numbers, spaces, hyphens, apostrophes, and periods only.`;
  }
  return "";
}
