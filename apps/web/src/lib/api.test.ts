import { describe, expect, it } from "vitest";

import { buildHeaders } from "./api";

describe("buildHeaders", () => {
  it("sets content-type when a body is present", () => {
    expect(buildHeaders("POST", true, null)["content-type"]).toBe("application/json");
  });

  it("attaches the CSRF token on unsafe methods", () => {
    expect(buildHeaders("PATCH", true, "tok123")["x-csrf-token"]).toBe("tok123");
  });

  it("omits the CSRF token on safe methods", () => {
    expect(buildHeaders("GET", false, "tok123")["x-csrf-token"]).toBeUndefined();
  });

  it("omits the CSRF token when none is set", () => {
    expect(buildHeaders("POST", true, null)["x-csrf-token"]).toBeUndefined();
  });
});
