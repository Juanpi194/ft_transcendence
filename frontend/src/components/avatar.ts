// Funciones puras del avatar. Viven aparte de Avatar.tsx para poder
// probarlas sin renderizar nada (y porque un .tsx solo debe exportar componentes).

// Letra que se pinta dentro del círculo cuando el usuario no tiene foto:
// la primera del nombre y, si no hay nombre, la del usuario.
export function initialOf(displayName: string, username: string): string {
  const source = displayName.trim() || username.trim()
  // [...texto] separa por caracteres reales (no por unidades de UTF-16),
  // así un emoji no se parte por la mitad y sale roto.
  const first = [...source][0]
  return first ? first.toUpperCase() : "?"
}

// Tono (0-359) del color de fondo del avatar. Sale del username para que cada
// persona tenga siempre el mismo color sin guardar nada en ningún sitio.
export function avatarHue(username: string): number {
  let hue = 0
  for (const char of username) {
    // Se hace el resto en cada vuelta para que el número nunca crezca sin límite
    hue = (hue * 31 + (char.codePointAt(0) ?? 0)) % 360
  }
  return hue
}
