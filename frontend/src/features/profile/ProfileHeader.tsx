import { useState } from "react"
import { Link } from "react-router"
import { useTranslation } from "react-i18next"
import { Avatar } from "../../components/Avatar"
import { Button } from "../../components/Button"
// Solo para que el enlace «Mensaje» se vea igual que un botón con borde
import buttonStyles from "../../components/Button.module.css"
import { countWithMine } from "../../lib/counts"
import { formatJoinedDate } from "../../lib/time"
import { isFollowing } from "../../mocks"
import type { User } from "../../types"
import styles from "./ProfileHeader.module.css"

type ProfileHeaderProps = {
  user: User
  // ¿Es el perfil del usuario actual? Entonces no se puede seguir ni escribir a uno mismo
  isMe: boolean
}

export function ProfileHeader({ user, isMe }: ProfileHeaderProps) {
  const { t } = useTranslation()
  // Si ya le seguía en los datos de prueba, el contador de seguidores ya me incluye
  const followedInData = isFollowing(user.username)
  // «Siguiendo ahora» es estado local; el contador no es estado: se recalcula
  // en cada render a partir de él (así volver a pulsar lo resta sin duplicar).
  const [following, setFollowing] = useState(followedInData)
  const followersCount = countWithMine(user.followersCount, followedInData, following)

  return (
    <section className={styles.header}>
      {/* Sin portada, un degradado. alt="" porque es decoración. */}
      {user.bannerUrl ? (
        <img className={styles.banner} src={user.bannerUrl} alt="" />
      ) : (
        <div className={`${styles.banner} ${styles.noBanner}`} />
      )}

      <div className={styles.body}>
        <div className={styles.row}>
          <div className={styles.avatar}>
            <Avatar user={user} size="xl" />
          </div>

          <div className={styles.actions}>
            {isMe ? (
              <Button variant="outline" disabled title={t("comingSoon.title")}>
                {t("profile.editProfile")}
              </Button>
            ) : (
              <>
                <Link to="/chat" className={`${buttonStyles.button} ${buttonStyles.outline} ${styles.messageLink}`}>
                  <span aria-hidden="true" className={styles.emoji}>✉️ </span>
                  {t("profile.message")}
                </Link>
                {/* Sin aria-pressed: el texto visible (Seguir / Siguiendo) ya dice el
                    estado, y si el lector también anunciara «pulsado» lo diría dos veces. */}
                <Button
                  variant={following ? "outline" : "primary"}
                  onClick={() => setFollowing((prev) => !prev)}
                >
                  {following ? t("profile.following") : t("profile.follow")}
                </Button>
              </>
            )}
          </div>
        </div>

        <p className={styles.name}>{user.displayName}</p>
        <p className={styles.username}>@{user.username}</p>
        {user.bio && <p className={styles.bio}>{user.bio}</p>}

        <p className={styles.meta}>
          <span>
            <span aria-hidden="true">📍 </span>
            {user.campus}
          </span>
          <span>
            <span aria-hidden="true">📅 </span>
            {t("profile.joined", { date: formatJoinedDate(user.joinedAt) })}
          </span>
        </p>

        <p className={styles.counts}>
          <span>
            <strong>{user.followingCount}</strong> {t("profile.followingLabel")}
          </span>
          <span>
            <strong>{followersCount}</strong> {t("profile.followersLabel", { count: followersCount })}
          </span>
        </p>
      </div>
    </section>
  )
}
