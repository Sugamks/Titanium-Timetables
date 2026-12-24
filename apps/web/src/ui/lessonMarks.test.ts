import { describe, expect, it } from "vitest";
import { cardShortLabel, classListOf, isJoinedLesson, joinedShort } from "./lessonMarks";

describe("lessonMarks", () => {
  it("classListOf prefers sections array", () => {
    expect(classListOf({ sections: ["G1A", "G1B"], section: "G1A" })).toEqual(["G1A", "G1B"]);
  });

  it("classListOf splits section string", () => {
    expect(classListOf({ section: "G1A, G1B" })).toEqual(["G1A", "G1B"]);
  });

  it("isJoinedLesson detects multi-class", () => {
    expect(isJoinedLesson({ sections: ["G1A", "G1B"] })).toBe(true);
    expect(isJoinedLesson({ section: "G1A" })).toBe(false);
  });

  it("joinedShort summarizes", () => {
    expect(joinedShort({ sections: ["G1A", "G1B"] })).toBe("G1A + G1B");
    expect(joinedShort({ sections: ["A", "B", "C", "D"] })).toBe("4 classes");
  });

  it("cardShortLabel joins teacher subject section", () => {
    expect(
      cardShortLabel({
        teacher_short: "TA",
        short: "PE",
        section_short: "G1A",
      })
    ).toBe("TA · PE · G1A");
  });
});
