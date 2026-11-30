import type { User } from "../types"
import { avatarHue, initialOf } from "./avatar"
import styles from "./Avatar.module.css"

type AvatarProps = {
  user: User
  size?: "sm" | "md" | "lg" | "xl"
}

export function Avatar({ user, size = "md" }: AvatarProps) {
  const classes = `${styles.avatar} ${styles[size]}`

  // alt="" a propósito: el nombre del usuario siempre aparece escrito al lado,
  // así que repetirlo en la imagen haría que el lector de pantalla lo dijera dos veces.
  if (user.avatarUrl) {
    return <img className={classes} src={user.avatarUrl} alt="" />
  }

  // Sin foto: círculo de color con la inicial. El color sale del username
  // (cada usuario el suyo), por eso va en línea y no en el CSS.
  return (
    <span
      className={`${classes} ${styles.initial}`}
      style={{ background: `hsl(${avatarHue(user.username)} 55% 45%)` }}
      aria-hidden="true"
    >
      {initialOf(user.displayName, user.username)}
    </span>
  )
}
