import { describe, expect, it } from "vitest";
import { filterPlainName, hasInvalidPlainChars, isPlainName, plainNameError } from "./plainName";

describe("plainName", () => {
  it("allows school labels", () => {
    expect(isPlainName("GRADE 1")).toBe(true);
    expect(isPlainName("O'BRIEN")).toBe(true);
    expect(isPlainName("MATHS-I")).toBe(true);
  });

  it("rejects emoji and symbols", () => {
    expect(isPlainName("Maths 😀")).toBe(false);
    expect(isPlainName("Grade@1")).toBe(false);
    expect(filterPlainName("Grade@1😀 A")).toBe("Grade1 A");
    expect(plainNameError("Hi!")).toMatch(/letters/);
    expect(hasInvalidPlainChars("!")).toBe(true);
    expect(hasInvalidPlainChars("😀")).toBe(true);
    expect(hasInvalidPlainChars("Grade 1")).toBe(false);
  });
});
