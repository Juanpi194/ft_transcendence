<!--->TODO: La estructura del README<!--->
# FT_TRANSCENDENCE
Dos juegos independientes tematizados de 42: **ajedrez** (2 jugadores, en remoto o contra la IA) y **parchís** (de 2 a 4 jugadores).

Aquí encontrarás explicaciones de conceptos

## 🎯 MÓDULOS Y PUNTOS
> Para aprobar hacen falta **14 puntos**. Los módulos extra cuentan como bonus hasta un **máximo de 5 puntos** (14 + 5 = **19** puntos contables). Nuestra lista tiene **32 puntos** candidatos, así que tenemos margen por si algún módulo no se valida en la evaluación (módulo incompleto = 0 puntos).
>
> ⚠️ Los nombres de los módulos de juego están por confirmar contra el PDF del subject.

**Major = 2 pts** · **Minor = 1 pt**

### Base (lo que ya teníamos)

| #  | Categoría                          | Módulo                                                              | Tipo  | Pts   | Estado |
|----|------------------------------------|---------------------------------------------------------------------|:-----:|:-----:|:------:|
| 1  | 🌐 Web                             | 🧱 Use a framework for both the frontend and backend ¹              | Major | **2** | ⬜ |
| 2  | 🌐 Web                             | ⚡ Implement real-time features using WebSockets or similar technology | Major | **2** | ⬜ |
| 3  | 🌐 Web                             | 💬 Allow users to interact with other users (chat, profile, friends) | Major | **2** | ⬜ |
| 4  | 🌐 Web                             | 🗄️ Use an ORM for the database                                      | Minor | **1** | ⬜ |
| 5  | 👤 User Management                 | 👥 Standard user management and authentication                      | Major | **2** | ⬜ |
| 6  | 👤 User Management                 | 🪪 Remote authentication with OAuth 2.0 (42)                        | Minor | **1** | ⬜ |

### Juegos

| #  | Categoría                          | Módulo                                                              | Tipo  | Pts   | Juego | Estado |
|----|------------------------------------|---------------------------------------------------------------------|:-----:|:-----:|:-----:|:------:|
| 7  | 🎮 Gaming & user experience        | ♟️ Web-based game where users play against each other               | Major | **2** | Ajedrez | ⬜ |
| 8  | 🎮 Gaming & user experience        | 🌍 Remote players                                                    | Major | **2** | Los dos | ⬜ |
| 9  | 🎮 Gaming & user experience        | 👥 Multiplayer game (more than two players)                          | Major | **2** | Parchís | ⬜ |
| 10 | 🎮 Gaming & user experience        | 🎲 Add another game with user history and matchmaking                | Major | **2** | Parchís | ⬜ |
| 11 | 🤖 Artificial Intelligence         | 🧠 AI opponent for games ²                                           | Major | **2** | Ajedrez | ⬜ |
| 12 | 👤 User Management                 | 📊 Game statistics and match history                                 | Minor | **1** | Los dos | ⬜ |
| 13 | 🎮 Gaming & user experience        | 🏆 Tournament system                                                 | Minor | **1** | Ajedrez | ⬜ |
| 14 | 🎮 Gaming & user experience        | 👀 Spectator mode                                                    | Minor | **1** | Los dos | ⬜ |
| 15 | 🎮 Gaming & user experience        | 🎨 Game customization options                                        | Minor | **1** | Los dos | ⬜ |
| 16 | 🎮 Gaming & user experience        | 🏅 Gamification system (logros tipo *Blackhole*, *Common Core*...)   | Minor | **1** | Los dos | ⬜ |
| 17 | 🎮 Gaming & user experience        | 💭 Advanced chat features ³                                          | Minor | **1** | — | ⬜ |

### Extras opcionales

| #  | Categoría                          | Módulo                                                              | Tipo  | Pts   | Estado |
|----|------------------------------------|---------------------------------------------------------------------|:-----:|:-----:|:------:|
| 18 | 🌐 Web                             | 🌈 Custom-made design system with reusable components               | Minor | **1** | ⬜ |
| 19 | ♿ Accessibility & Internationalization | 🌍 Support for multiple languages (at least 3)                  | Minor | **1** | ⬜ |
| 20 | ♿ Accessibility & Internationalization | 🧭 Support for additional browsers                              | Minor | **1** | ⬜ |
| 21 | 🚀 DevOps                          | 📊 Monitoring system with Prometheus and Grafana                    | Major | **2** | ⬜ |
| 22 | 📈 Data & Analytics                | 📜 GDPR compliance features                                         | Minor | **1** | ⬜ |

¹ O bien los dos Minor: *Use a frontend framework* + *Use a backend framework* (también suman 2 pts).
² Las reglas y la IA las escribimos nosotros: usar una librería de ajedrez o un motor como Stockfish puede considerarse que resuelve el módulo entero.
³ Requiere tener implementado antes el chat básico (módulo 3).

### Resumen
| Concepto                                   | Puntos |
|--------------------------------------------|:------:|
| Base (6 módulos)                           | 10     |
| Juegos (11 módulos)                        | 16     |
| Extras opcionales (5 módulos)              | 6      |
| **Total candidato**                        | **32** |
| Mínimo para aprobar                        | 14     |
| Máximo contable (14 + 5 de bonus)          | 19     |
| **Margen sobre el mínimo**                 | **18** |
