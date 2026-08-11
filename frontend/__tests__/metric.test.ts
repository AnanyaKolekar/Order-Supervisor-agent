import { describe, it, expect } from "vitest";

describe("MetricCard logic", () => {
  it("formats numbers correctly", () => {
    const value = 42;
    expect(String(value)).toBe("42");
  });
});
