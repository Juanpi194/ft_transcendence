import type { ButtonHTMLAttributes } from "react"
import styles from "./Button.module.css"

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "outline" | "ghost"
}

export function Button({ variant = "primary", type = "button", className, ...rest }: ButtonProps) {
  // Se junta la clase de fuera (por ejemplo, para colocar el botón en un
  // layout) con las propias, en vez de pisarlas.
  const classes = [styles.button, styles[variant], className].filter(Boolean).join(" ")

  // type="button" por defecto: dentro de un <form>, un <button> sin type
  // enviaría el formulario sin que nadie lo haya pedido.
  return <button type={type} className={classes} {...rest} />
}
