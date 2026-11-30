import { describe, it, expect } from "vitest"
import { initialOf, avatarHue } from "./avatarHelpers"

describe("avatar", () => {
  it("primera letra del nombre en mayúscula", () => expect(initialOf("juan pablo", "juanpi")).toBe("J"))
  it("si no hay nombre, la del usuario", () => expect(initialOf("", "edu")).toBe("E"))
  it("si no hay nada, ?", () => expect(initialOf("", "")).toBe("?"))
  it("respeta tildes", () => expect(initialOf("élodie", "x")).toBe("É"))
  it("no parte un emoji por la mitad", () => expect(initialOf("🎉 Fiesta", "x")).toBe("🎉"))
  it("el color es estable y válido", () => {
    expect(avatarHue("marta")).toBe(avatarHue("marta"))
    expect(avatarHue("marta")).toBeGreaterThanOrEqual(0)
    expect(avatarHue("marta")).toBeLessThan(360)
  })
})
