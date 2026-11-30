import { describe, it, expect } from "vitest"
import i18n from "./index"

describe("i18n", () => {
  it("traduce al español", () => {
    expect(i18n.t("nav.home")).toBe("Inicio")
  })
  it("usa plurales", () => {
    expect(i18n.t("tweet.replies", { count: 1 })).toBe("1 respuesta")
    expect(i18n.t("tweet.replies", { count: 3 })).toBe("3 respuestas")
  })
  it("interpola nombres", () => {
    expect(i18n.t("tweet.retweetedBy", { name: "Juan Pablo" })).toBe("Juan Pablo lo retuiteó")
  })
})
