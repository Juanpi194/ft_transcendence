import { describe, it, expect } from "vitest"
import { formatTimeAgo, formatJoinedDate, formatFullDate } from "./time"

// Fecha fija para que los tests no dependan de la hora a la que se ejecutan.
const NOW = new Date(2026, 10, 30, 18, 0).getTime()
const ago = (ms: number) => new Date(NOW - ms).toISOString()
const MIN = 60_000, HOUR = 60 * MIN, DAY = 24 * HOUR

describe("time", () => {
  it("menos de un minuto es «ahora»", () => expect(formatTimeAgo(ago(30_000), NOW)).toBe("ahora"))
  it("una fecha futura es «ahora»", () => expect(formatTimeAgo(ago(-10_000), NOW)).toBe("ahora"))
  it("minutos", () => expect(formatTimeAgo(ago(5 * MIN), NOW)).toBe("hace 5 min"))
  it("horas", () => expect(formatTimeAgo(ago(2 * HOUR + 10 * MIN), NOW)).toBe("hace 2 h"))
  it("días", () => expect(formatTimeAgo(ago(3 * DAY), NOW)).toBe("hace 3 d"))
  it("fecha de alta", () => expect(formatJoinedDate(new Date(2026, 10, 12).toISOString())).toBe("noviembre de 2026"))
  it("fecha completa", () => expect(formatFullDate(new Date(2026, 10, 30, 16, 42).toISOString())).toBe("16:42 · 30 nov 2026"))
})
