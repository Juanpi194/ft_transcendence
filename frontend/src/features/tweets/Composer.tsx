import { useEffect, useRef, useState, type FormEvent, type KeyboardEvent } from "react"
import { useTranslation } from "react-i18next"
import { useSessionTweets } from "../../app/sessionTweetsContext"
import { Avatar } from "../../components/Avatar"
import { Button } from "../../components/Button"
import { getCurrentUser } from "../../mocks"
import type { Tweet } from "../../types"
import { canPublish, MAX_TWEET_LENGTH, tweetLength } from "./composerRules"
import styles from "./Composer.module.css"

type ComposerProps = {
  // "reply" solo cambia los textos; a quién se responde lo dice `replyToId`
  mode?: "tweet" | "reply"
  replyToId?: string
  // Se llama con el tweet ya creado (el modal ＋ la usa para cerrarse)
  onPublished?: (tweet: Tweet) => void
  autoFocus?: boolean
}

export function Composer({ mode = "tweet", replyToId, onPublished, autoFocus }: ComposerProps) {
  const { t } = useTranslation()
  const { publish } = useSessionTweets()
  const [text, setText] = useState("")
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  // Con `autoFocus`, React enfoca el textarea al montarse y no escribe el
  // atributo `autofocus` en el HTML. Pero dentro del modal ＋ el compositor se
  // monta con el <dialog> aún cerrado (ahí enfocar no hace nada), y es
  // showModal() quien decide dónde poner el foco al abrirlo: busca ese atributo,
  // y sin él enfoca el primer botón (la ×). Por eso se escribe a mano.
  useEffect(() => {
    if (autoFocus) textareaRef.current?.setAttribute("autofocus", "")
  }, [autoFocus])

  const placeholder = mode === "reply" ? t("composer.replyPlaceholder") : t("composer.placeholder")
  const remaining = MAX_TWEET_LENGTH - tweetLength(text)

  function handleSubmit(event: FormEvent) {
    // Sin esto el navegador recargaría la página al enviar el formulario
    event.preventDefault()
    // El botón ya está desactivado, pero Ctrl+Intro también llega hasta aquí
    if (!canPublish(text)) return
    const tweet = publish(text, replyToId)
    setText("")
    onPublished?.(tweet)
  }

  // Ctrl+Intro (o Cmd+Intro en Mac) publica sin tener que ir al botón.
  // requestSubmit() hace lo mismo que pulsar el botón: lanza el evento submit.
  function handleKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) {
      event.preventDefault()
      event.currentTarget.form?.requestSubmit()
    }
  }

  return (
    <form className={styles.composer} onSubmit={handleSubmit}>
      <Avatar user={getCurrentUser()} />

      <div className={styles.main}>
        {/* Un textarea sin <label> no tiene nombre para el lector de pantalla:
            el placeholder desaparece al escribir, así que el nombre va en aria-label */}
        <textarea
          ref={textareaRef}
          className={styles.textarea}
          aria-label={placeholder}
          placeholder={placeholder}
          value={text}
          onChange={(event) => setText(event.target.value)}
          onKeyDown={handleKeyDown}
          autoFocus={autoFocus}
          rows={3}
        />

        <div className={styles.footer}>
          {/* Todavía no hay subida de imágenes: el botón está pero desactivado.
              El emoji suelto no es un buen nombre, así que el nombre va en aria-label. */}
          <Button
            variant="ghost"
            disabled
            title={t("composer.addImage")}
            aria-label={t("composer.addImage")}
          >
            <span aria-hidden="true">🖼️</span>
          </Button>

          {/* El contador y el botón van juntos: si falta sitio, bajan de línea a la vez */}
          <div className={styles.submit}>
            {/* Región "polite": el lector de pantalla dice cuántos caracteres
                quedan sin interrumpir a quien está escribiendo */}
            <span
              className={remaining < 0 ? `${styles.counter} ${styles.over}` : styles.counter}
              aria-live="polite"
            >
              {t("composer.remaining", { count: remaining })}
            </span>

            <Button type="submit" disabled={!canPublish(text)}>
              {mode === "reply" ? t("composer.reply") : t("composer.publish")}
            </Button>
          </div>
        </div>
      </div>
    </form>
  )
}
