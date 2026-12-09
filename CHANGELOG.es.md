# Changelog

Todos los cambios notables de career-mode se documentan en este archivo.

El formato se basa en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/), y este proyecto sigue el [Versionado Semántico](https://semver.org/lang/es/).

[English](CHANGELOG.md)

## [Unreleased]

### Agregado

- **No AI Interviews Message:** un séptimo mensaje, para bajarse de un proceso
  con una entrevista con IA, en vivo o grabada; `/digest-email` lo deja como
  borrador en Gmail, le pone al hilo las etiquetas `Needs Attention` y
  `No More AI`, y registra el rechazo cuando el usuario lo manda; `/reply` lo
  deja como borrador. Un pedido de video de presentación sigue recibiendo el
  link del video.
- **Link de la reunión:** una entrevista tiene su propio campo de link de la reunión, que se abre como los demás links; la sincronización con Google Calendar lo completa desde la invitación y de ella solo guarda en las notas la contraseña, si tiene.
- **Ajuste del Google Doc del CV (`CV_DOC_ID`):** el ID del Google Doc en el que
  está escrito el CV, para que los skills lo abran y editen el CV en sí.
- **`/go-hunting`:** recorre las bolsas de trabajo de las plataformas donde el
  usuario tiene perfil, verifica que cada una permita postularse con AI, lee los
  trabajos recientes y se postula a los que encajan, respondiendo las preguntas;
  pide una sola vez la página de cada bolsa y guarda un registro de cada
  plataforma en `profile/job_boards.md`.
- **`/ui`:** hace un cambio chico al aspecto de la app (un color, un emoji, un
  texto) con el modelo más barato, manteniendo los textos en ambos idiomas y
  los colores distinguibles.

### Cambiado

- **Demo en GitHub Pages:** la demo pública ahora es una versión estática y de
  solo lectura (`demo/build_static.py`, publicada por
  `.github/workflows/demo.yml`), con las fechas corridas al día de quien la
  mira, así que ya no falla los lunes y martes.
- **Notas de archivo:** archivar una empresa a mano (su tarjeta, el formulario de su evento o Follow Up) escribe la nota en el formato de las notas, empezando con 🗒️.
- **Notas de los eventos:** los skills las escriben como una lista, el recruiter en su línea `Recruiter:` y después una línea con emoji por dato (rol, stack, condiciones, sueldo, proceso...), nunca una sola línea de texto; el timeline de Companies muestra sus líneas.
- **`/digest-email`:** responde los rechazos con el Application Rejected Message y los registra, dejando el hilo en la bandeja de entrada; `/reply-rejected` ya no existe.
- **`/reply`:** `/reply-recruiter` ahora es `/reply`, más simple: siempre parte del Proposal Reply Message, tal cual con `--short` o adaptado a lo que preguntó el recruiter, y registra el contacto en el Calendar.
- **Tablas de las skills:** `/wake-up`, `/apply-pending`, `/digest-email` y `/links-inbox` pintan sus tablas finales, dibujadas como texto dentro de un bloque `diff`, según lo que tenés que hacer: rojo cuando tenés que actuar, verde cuando está hecho.
- **Proyecto:** `run-local.sh` ahora es `start.sh`, el par de `stop.sh`.
- **Proyecto:** las instrucciones para agentes viven en `AGENTS.md`, que lee cualquier agente; `CLAUDE.md` solo lo importa.
- **`/write-daily-post`:** cada post sale como una lección de ingeniería, un
  experimento con flujos de AI, una nota de arquitectura o un caso del propio
  trabajo del usuario; un tema fuera de eso se escribe desde ese ángulo, y
  quedan afuera las quejas y los memes sin contenido.
- **Los skills de rutina corren en un modelo intermedio:** `/wake-up`,
  `/links-inbox`, `/apply-pending`, `/apply-email`, `/apply-site`,
  `/digest-email`, `/reply-rejected`, `/reply-recruiter` y `/write-daily-post`
  fijan `model: sonnet`, así corren más rápido y más barato con cualquier
  modelo de la sesión.

## [0.3.0] - 2026-11-12

### Añadido

- **`/digest-email`:** un solo comando para el correo: hace lo que hacía
  `/check-email`, etiqueta con `Interviews` los hilos que proponen o confirman
  una entrevista, con `Rejected` los rechazos, con `Needs Attention` los que le
  piden algo al usuario, hace el seguimiento de las postulaciones por email cuyo
  hilo quedó en silencio 7 días (el último mensaje es del usuario y tiene 7 días
  o más, aunque la empresa haya contestado antes) y las etiqueta `Follow Up`, y
  termina con una tabla de Name, Subject y Action. Cada follow-up se reconoce
  por su rol y su dirección, así que el de un recruiter no bloquea otra
  postulación de la misma empresa.

- **Demo:** `demo/` tiene una demo con datos inventados (100 empresas en inglés y español, eventos de todos los
  tipos en las últimas dos semanas, un perfil y mensajes inventados), que se inicia con `./demo/run-demo.sh` en su
  propio puerto, base de datos y perfil y sin `.env`. `server/run.py` acepta `--profile-dir` y `--env` para eso.

- **Versión de la app:** el menú lateral ahora muestra la versión de la app,
  en texto gris chico abajo de todo, a partir de un nuevo `GET /api/version`
  que lee el último encabezado `## [x.y.z]` de este archivo.

- **`/wake-up`, `/links-inbox` y `/write-daily-post`:** estas skills ahora son
  parte del repo. `/wake-up` es la rutina de la mañana en un solo comando:
  ejecuta `/links-inbox`, `/apply-pending` y `/digest-email`, y termina con sus
  tablas.

- **Ajuste de video de presentación:** un nuevo ajuste `INTRO_VIDEO_URL`
  (Settings, debajo de Google Calendar ID) guarda un link al video de
  presentación del usuario. `/apply-pending`, `/apply-site`, `/apply-email` y
  `/digest-email` dan ese link cada vez que una postulación, un formulario o
  un recruiter pide un video, en vez de saltear ese paso o cancelar.

### Eliminado

- **Sync Google Tasks:** el botón del Calendar, la sección de la página Pending,
  la ruta `/api/google-tasks/sync` y los tres ajustes `GOOGLE_TASKS_*`. Los
  links se encolan desde la página Pending.
- **`/sync-aiapply`:** eliminado.
- **`/check-email` y `/follow-up-email-application`:** ahora son
  `/digest-email`; `/apply-pending` se ejecuta solo.

### Corregido

- **Calendar:** la vista semanal ahora ordena los eventos de cada día
  estrictamente por hora; antes los agrupaba primero por tipo de evento
  (aplicación, nota, etapas de entrevista...) y recién dentro de cada grupo
  ordenaba por hora.

## [0.2.0] - 2026-11-04

### Añadido

- **Archivar (desaparecida) en el formulario de un evento:** un botón a la izquierda de Eliminar, en el formulario que edita un evento, archiva a mano la empresa de ese evento (👻 Desaparecida), como el Archivar de la tarjeta de la empresa. Se muestra mientras la empresa está activa, y no en un link en cola ni en un archivo.
- **`./backup-data.sh --open`:** abre la carpeta del backup al terminar también cuando el script no se corre desde una terminal (desde un pipe o una herramienta); desde una terminal ya lo hacía.
- **`/follow-up-email-application`:** hace el seguimiento, sin preguntar, de las postulaciones enviadas por email que no tuvieron respuesta en 7 días o más, una sola vez cada una, como respuesta en su mismo hilo de Gmail con el mensaje Application Follow-up en el idioma de la postulación, y registra cada una en el Calendar como una nota "Follow up".
- **Menú colapsable:** el menú lateral puede mostrar solo sus iconos, con el favicon en lugar del logo y un tooltip en cada icono. Un botón arriba a la derecha del logo lo hace, y se colapsa solo cuando la ventana es muy angosta para el contenido (menos de 1.240 px); lo que elijas con el botón se mantiene hasta que la ventana cruce ese ancho.
- **Cómo se cerró una empresa archivada:** el tag de una empresa archivada en Empresas dice la razón (👻 Desaparecida, ❌ Rechazo, 🚩 Alerta roja, ⏸️ En pausa o 🎉 Oferta), con un color como el del emoji, y la API lo dice con un `closedBy` derivado en cada empresa. Desaparecida es un archivo a mano.
- **Sync Google Tasks:** un botón junto al de Google Calendar en el Calendario lee las tareas abiertas de Google Tasks del usuario (con la API de Google Tasks), pone en cola cada link de empleo que tengan como aplicación pendiente, una sola vez, y marca esas tareas como hechas. Sin sus tres ajustes (nuevos, con los pasos) lo dice y enlaza a Settings; el botón de Google Calendar hace lo mismo.
- **`/sync-aiapply`:** lee las notificaciones de AIApply.io en Gmail y registra cada respuesta positiva de una empresa (una invitación a entrevista, un assessment, un seguimiento) como una application web, una sola vez, con la empresa como agency o como client. Sus avisos "Not this time" pasan a la papelera cuando ya no queda nada por registrar de ellos.
- **`/reply-rejected`:** busca los rechazos que las empresas enviaron al Gmail del usuario y responde a cada uno, una sola vez, agradeciendo y diciendo que seguirán en contacto, archiva el mail y registra el rechazo en el Calendar.
- **`/check-email`:** ordena el Gmail reciente y ejecuta `/sync-aiapply`, `/reply-rejected` y `/reply-recruiter` sobre lo que encuentra.
- **`/wake-up`:** la rutina de inicio del día en un solo comando: ejecuta `/check-email` y después `/apply-pending`.
- **Preguntas abiertas desde el perfil:** `/apply-pending`, `/apply-site` y `/submit-profile` responden las preguntas abiertas de un formulario sobre cómo trabaja el usuario (uso de IA, proceso, testing, assessments) con una sección nueva "How I work" de `profile/profile.md`, en lugar de detenerse a preguntar.

### Cambiado

- **Colores de los eventos en el Calendario:** una application es una píldora blanca, y la HR intro verde oscuro con texto blanco y el teléfono rojo ☎️, para que resalte como la entrevista técnica. Con la página abierta, una entrevista (HR intro, técnica o cultural) tiene un borde rojo que aparece y se desvanece lento desde 10 minutos antes de su hora hasta 30 minutos después.
- **`/apply-pending`:** aplica también a puestos híbridos y presenciales, borra sin preguntar un link cuyo proceso tiene una entrevista con IA en cualquier etapa, y anota una página general de búsquedas (una lista de puestos, un alta como talento) en el perfil para `/submit-profile` en lugar de dejarla pendiente.
- **Los links de los emails quedan como son:** el conector de Gmail reescribe cada link que envía como una redirección de `google.com/url`, así que una respuesta con un link (de `/check-email` cuando el usuario pide contestar un hilo, o un mensaje de `/follow-up-email-application` con un link) sale por el `POST /api/mail/send` de la app, que ahora acepta `inReplyTo` (el `Message-Id` del email que contesta) para enviarla en ese hilo.
- **Las pestañas de Empresas siguen a la empresa:** al escribir un nombre en el buscador se elige la pestaña Activas o Archivadas donde está, y un link a una empresa (el edificio del formulario del Calendario, un link "via") abre la pestaña en la que está.
- **Flecha de Company en el formulario del Calendario:** es un icono de edificio que lleva a la ficha de la empresa en Empresas, en vez de una flecha que abría su web o su página de LinkedIn en otra pestaña; la ficha las muestra.
- **Empresa en cada evento nuevo:** el formulario de Update, el de New application y la sincronización con Google Calendar piden una sola Empresa, con una etiqueta Agency (por defecto) o Client al lado. Un client tiene un campo opcional A través de una agency. Al escribir el nombre de una empresa que ya existe se elige esa, y su etiqueta la sigue. Un nombre que ya existe con la otra etiqueta se rechaza, así no se crea una empresa dos veces.
- **Mensajes pasivos:** un mensaje pasivo necesita una agency o un client, así que el recruiter de una empresa que contrata directo se registra en el client. Las bases de datos existentes se migran al arrancar.
- **`/reply-recruiter`:** registra al empleador directo como client, y a una agency como agency.
- **`/apply-pending`:** un JD Post se descarta cuando se actualizó por última vez hace un mes o más, y ninguna tecnología descarta un post: lo que cuenta es Python o JavaScript, y las otras herramientas se pueden aprender.
- **Página de la empresa (Company Home):** el formulario de New application ya no la exige para una agency: es opcional para toda empresa, y un enlace que se escribe sigue teniendo que ser una página de empresa de LinkedIn.
- **Salida de los skills:** `/sync-aiapply`, `/reply-rejected`, `/check-email`, `/reply-recruiter` y `/apply-pending` ya no cuentan qué hicieron, salvo que el comando lleve `--verbose`. Los fallos, lo que necesita al usuario y los borradores de respuesta se muestran siempre.
- **Una empresa, una API:** las agencies y los clients son una sola lista de empresas, cada una agency o client (`companyType`), con el nombre único sea cual sea: el mismo nombre ya no se puede crear dos veces, ni por la API ni por un formulario. Un evento tiene un `companyId` (su client, o su agency si no hay client) y un `viaCompanyId` (la agency por la que llegó un client). El estado de una empresa se deriva de sus eventos en lugar de guardarse. La página de Companies, Follow Up, los formularios, la sincronización con Google Calendar, los backups (`companies.csv` tiene una columna `company_type`, y los archivos de backup anteriores se siguen cargando) y los skills lo usan. Las bases de datos existentes se migran al arrancar.

### Eliminado

- `/api/agencies` y `/api/clients`: usa `/api/companies`, con `?companyType=agency` o `client` para quedarte con un tipo, y `?companyId=` en `/api/events` en lugar de `?agencyId=` y `?clientId=`.

## [0.1.1] - 2026-10-20

### Añadido

- **Pendientes:** se pueden encolar varios links a la vez, uno por línea. Cada link se comprueba y se encola en orden, y un resumen dice qué se encoló, qué se omitió y qué falló. Lo que no se pudo encolar se queda en el cuadro.
- **Backups:**
  - `profile.pdf` y `outreach.pdf` en `backup/profile/`, impresos con Chrome o Chromium.
  - Una copia del `.env` en `backup/env/env`, legible solo por el usuario.
  - Los posts diarios, con su log.
  - La carpeta del backup se abre después de ejecutarlo desde una terminal.
  - `restore-backup.sh` restaura el `.env` y los posts diarios, y guarda una copia de seguridad de ambos antes de reemplazarlos.
- **CLI:** comandos `profile-pdf` y `outreach-pdf` en `server/cli.py`.
- **Skills:**
  - `/commit`: hace commit en la rama actual con el autor por defecto y un mensaje de una línea, y nunca hace push.
- **Tests y CI:** una suite de pytest para el servidor, una de Node para el front end, `run-tests.sh` y un workflow de GitHub Actions que ejecuta ambas en cada push. Un test falla cuando algo del perfil real aparece en un archivo versionado.
- **Proyecto:** `.github/FUNDING.yml` y una sección de Git en `CLAUDE.md`.

### Cambiado

- **Seguimiento:** los días se cuentan desde la última aplicación en lugar del primer evento. El mensaje de un recruiter cuenta como aplicación, y una empresa sin ninguna usa su último evento.
- **Español:** la interfaz y `README.es.md` usan español neutro.
- **`/apply-pending`:**
  - Busca primero el link, para no aplicar dos veces al mismo JD Post.
  - Elige el canal según lo que dice el JD Post, escribe el asunto del email y elige el mensaje en el idioma del JD Post.
  - Procesa la cola de pendientes cuando se ejecuta sin un link.
  - Lee JD Posts de LinkedIn, primero con WebFetch y después en la extensión de Chrome, y abre Chrome para cualquier otra página que no pueda leer.
- **`/apply-email` y `/apply-site`:** ambos informan si la aplicación se envió o por qué se detuvo. `/apply-site` se detiene ante captchas y cuentas por crear, deja el formulario abierto cuando se atasca y responde por sí mismo las preguntas del formulario.
- **`/reply-recruiter`:** una entrada de Calendar por conversación, solo las tecnologías por las que pregunta el recruiter, y sin necesidad de leer otro skill.
- **`/setup`:** ofrece el `outreach.md` del backup y puede enviar un email de prueba a la dirección del propio usuario.

### Eliminado

- Los ajustes `BACKUP_DIR` y `CAREER_MODE_DB`. La base de datos es siempre `data/career-mode.db` y los backups van siempre a `backup/`. Las líneas antiguas en un `.env` se ignoran.

### Corregido

- `/apply-pending` registraba una aplicación antes de enviarla. Ahora la registra solo cuando ya salió.
- `/read-cv` crea su carpeta de backups con permisos privados.
- Un `.env` restaurado ya no puede mover la base de datos ni terminar en una carpeta que git no ignora.

### Seguridad

- La copia del `.env` en el backup es legible solo por el usuario, y siempre está en `backup/`, que git ignora.

## [0.1] - 2026-10-13

Primera versión.

[Unreleased]: https://github.com/victormarcias/career-mode/compare/0.3.0...HEAD
[0.3.0]: https://github.com/victormarcias/career-mode/compare/0.2.0...0.3.0
[0.2.0]: https://github.com/victormarcias/career-mode/compare/0.1.1...0.2.0
[0.1.1]: https://github.com/victormarcias/career-mode/compare/0.1...0.1.1
[0.1]: https://github.com/victormarcias/career-mode/releases/tag/0.1
