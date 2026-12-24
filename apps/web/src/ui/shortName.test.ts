import { describe, expect, it } from "vitest";
import { shortFromYear } from "./shortName";

describe("shortFromYear", () => {
  it("uses the last two digits of the first year", () => {
    expect(shortFromYear("2026-27")).toBe("26");
    expect(shortFromYear("2026")).toBe("26");
    expect(shortFromYear("2027-28")).toBe("27");
  });
});
