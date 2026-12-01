import { hierarchy, treemap, treemapSquarify } from "d3-hierarchy"
import { interactionCount } from "../../../lib/counts"
import type { Tweet } from "../../../types"

// Lógica pura del mapa de «Para ti» (sin React): dónde va cada rectángulo,
// cuánto pesa cada tweet, cómo de caliente está y qué tamaño de letra le toca.

export type TileRect = { id: string; x: number; y: number; width: number; height: number }
export type TileSize = "large" | "medium" | "small" | "tiny"

// Peso de un tweet en el mapa: sus interacciones, pero nunca menos de 1.
// Con 0 el rectángulo tendría área 0 y desaparecería del mapa.
export function tileWeight(tweet: Tweet): number {
  return Math.max(interactionCount(tweet), 1)
}

// «Racha» de cada tweet entre 0 y 1: sus interacciones de la última hora
// divididas entre las del tweet más caliente (que vale 1). Si nadie tiene
// ninguna, el máximo es 0 y dividir daría NaN, así que todo vale 0.
export function heatById(tweets: Tweet[]): Map<string, number> {
  const max = Math.max(0, ...tweets.map((t) => t.interactionsLastHour))
  const heat = new Map<string, number>()
  for (const tweet of tweets) {
    heat.set(tweet.id, max === 0 ? 0 : tweet.interactionsLastHour / max)
  }
  return heat
}

// Dato que le pasamos a d3. Solo las hojas (los tweets) traen peso; la raíz
// no, y por eso `.sum()` usa `weight ?? 0`.
type TileDatum = { id: string; weight?: number; children?: TileDatum[] }

// Calcula el rectángulo de cada tweet dentro de un área de `width` x `height`.
// El área de cada uno es proporcional a su peso. Si hay un tweet expandido,
// ocupa más o menos la mitad del mapa.
export function layoutTiles(
  tweets: Tweet[],
  width: number,
  height: number,
  expandedId: string | null,
): TileRect[] {
  // Primer render: el contenedor todavía mide 0 px. No hay nada que repartir.
  if (width <= 0 || height <= 0 || tweets.length === 0) return []

  const total = tweets.reduce((sum, t) => sum + tileWeight(t), 0)

  const leaves: TileDatum[] = tweets.map((tweet) => {
    const own = tileWeight(tweet)
    if (tweet.id !== expandedId) return { id: tweet.id, weight: own }
    // Para que el expandido se lleve la mitad, tiene que pesar lo mismo que
    // todos los demás juntos. Si ya pesa más (o es el único), se queda con su
    // peso: así nunca se encoge al expandirlo.
    const others = total - own
    return { id: tweet.id, weight: Math.max(others, own) }
  })

  const root = hierarchy<TileDatum>({ id: "root", children: leaves })
    .sum((d) => d.weight ?? 0)
    // De mayor a menor: el algoritmo de d3 reparte mejor así (rectángulos
    // menos alargados) y el tweet más grande queda arriba a la izquierda.
    .sort((a, b) => (b.value ?? 0) - (a.value ?? 0))

  // Sin padding y sin redondear: así las áreas son exactas y suman el total.
  // Al calcularlo, d3 añade x0, y0, x1, y1 (esquinas del rectángulo) a cada nodo.
  const laidOut = treemap<TileDatum>().size([width, height]).tile(treemapSquarify)(root)

  return laidOut.leaves().map((leaf) => ({
    id: leaf.data.id,
    x: leaf.x0,
    y: leaf.y0,
    width: leaf.x1 - leaf.x0,
    height: leaf.y1 - leaf.y0,
  }))
}

// Tamaño de un rectángulo, para decidir cuánto contenido cabe dentro.
export function tileSize(rect: TileRect): TileSize {
  // Diminuto: ni una línea de 13 px con su número cabe entera (la línea mide
  // ~17 px de alto y tres cifras ~22 px de ancho, más 1 px de borde por cada
  // lado). Mejor no escribir nada que enseñar la mitad de un número. Basta con
  // que falte ancho o alto, y el límite va por debajo (< 28, < 20), al revés
  // que los demás: un rectángulo de 28x20 justos todavía lo enseña.
  if (rect.width < 28 || rect.height < 20) return "tiny"
  if (rect.width > 140 && rect.height > 90) return "large"
  if (rect.width > 70 && rect.height > 45) return "medium"
  return "small"
}
