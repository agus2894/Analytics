# Recorrido del proyecto — Hospital Analytics

Este documento registra el avance del proyecto, etapa por etapa, para que el equipo
pueda seguir el estado de trabajo y retomarlo fácilmente.

## 1. Contexto y objetivo

Se inicia el desarrollo de **Hospital Analytics**, una plataforma web para centralizar,
almacenar y analizar indicadores estadísticos hospitalarios agregados (Terapia
Intensiva, Unidad Coronaria, Internación general, Cuidados mínimos, Maternidad y
otros sectores).

Puntos clave del alcance acordado:

- Es un **circuito separado** del Excel compartido que los referentes hospitalarios
  ya usan a diario; ese procedimiento sigue funcionando igual, de manera independiente.
- Solo se registran **datos numéricos agregados**. No se importan evoluciones
  clínicas ni información identificable de pacientes.
- La carga es **manual**, vía interfaz web, un registro único por sector y fecha,
  permitiendo cargar fechas pasadas, completar días pendientes y corregir registros
  con historial de modificaciones.
- Los **pases** entre servicios se registran con detalle por servicio de destino,
  calculando el total automáticamente, sin datos de pacientes.

## 2. Tecnologías definidas

- **Backend:** Python 3.13 + Django 5.2 (LTS)
- **Base de datos:** PostgreSQL 17
- **Driver DB:** psycopg 3
- **Frontend:** HTML5, CSS3, Bootstrap
- **Variables de entorno:** python-dotenv
- **Análisis/visualización:** Power BI (integración futura)
- **Control de versiones:** Git y GitHub

## 3. Metodología de trabajo

Se avanza por **etapas verificables**, con aprobación antes de pasar a la siguiente:

1. Preparación del entorno ← **completada**
2. Creación del proyecto Django
3. Configuración PostgreSQL (conexión desde Django)
4. Autenticación
5. Catálogo de sectores
6. Registros diarios
7. Módulo de indicadores
8. Módulo de pases
9. Historial y reportes
10. Dashboard
11. Integración con Power BI

Arquitectura modular planeada en apps Django: `usuarios`, `sectores`, `registros`,
`indicadores`, `movimientos`, `reportes`, `dashboard`.

## 4. Verificación del entorno (Etapa 1)

| Componente | Resultado |
|---|---|
| Python 3.13.5 | ✅ Instalado |
| pip 25.1.1 | ✅ Instalado |
| Módulo `venv` | ✅ Disponible |
| Git 2.47.3 | ✅ Instalado |
| Permisos sudo | ✅ Disponibles |
| Espacio en disco | ✅ 404 GB libres |
| PostgreSQL (servidor/cliente) | ❌ No estaba instalado → se instaló |

## 5. Acciones realizadas

### Instalación de PostgreSQL 17 (vía `apt`, con autorización del usuario)

- Paquetes: `postgresql`, `postgresql-17`, `postgresql-client-17`,
  `postgresql-contrib` y dependencias.
- Clúster `main` creado e iniciado automáticamente, escuchando en `127.0.0.1:5432`.
- Verificado con `SELECT version();` → `PostgreSQL 17.12 (Debian 17.12-0+deb13u1)`.

### Base de datos de desarrollo creada

- Rol de aplicación dedicado: `hospital_analytics` (no se usa el superusuario
  `postgres` desde la app).
- Base de datos: `hospital_analytics_db`, con owner `hospital_analytics`,
  encoding `UTF8`.
- Conexión probada exitosamente con el nuevo rol.
- Contraseña generada aleatoriamente (32 caracteres) y guardada **solo** en el
  archivo local `.env` (no versionado).

### Entorno virtual Python creado (`.venv/`)

```
Django==5.2.20
psycopg==3.3.10
psycopg-binary==3.3.10
python-dotenv==1.2.4
asgiref==3.13.0
sqlparse==0.6.1
```

### Archivos base creados

| Archivo/carpeta | Contenido |
|---|---|
| `requirements.txt` | Dependencias congeladas del entorno virtual |
| `.gitignore` | Excluye `.venv`, `.env`, `*.sqlite3`, backups de BD, archivos de editor, etc. |
| `.env` | Variables reales (SECRET_KEY, credenciales DB) — **no versionado** |
| `.env.example` | Plantilla de variables sin secretos, para que cualquier dev configure su propio `.env` |
| `README.md` | Descripción del proyecto, stack, estructura de carpetas, instrucciones de instalación |
| `templates/`, `static/` | Carpetas placeholder para plantillas y estáticos compartidos |

### Estructura de carpetas prevista

Las apps Django se crean en etapas futuras; todavía no existen.

```
Analytics/
├── .venv/
├── .env
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
├── manage.py          ← se crea en Etapa 2
├── config/             ← se crea en Etapa 2
├── usuarios/
├── sectores/
├── registros/
├── indicadores/
├── movimientos/
├── reportes/
├── dashboard/
├── templates/
└── static/
```

### Git

Repositorio inicializado localmente (`git init`) y archivos agregados al
*staging* (`git add`). **El equipo se encarga directamente de los commits y de
subir el repositorio a GitHub** — no se realizó ningún commit desde la asistencia.

## 6. Etapa 2 — Creación del proyecto Django (completada)

### Proyecto Django creado

- Se ejecutó `django-admin startproject config .` dentro de la carpeta del
  repositorio, generando `manage.py` y el paquete `config/` (`settings.py`,
  `urls.py`, `wsgi.py`, `asgi.py`).
- El proyecto Django se integró sobre la estructura de carpetas ya existente
  (`templates/`, `static/`), sin sobrescribir archivos previos.

### Configuración de `config/settings.py`

- **Variables de entorno:** se incorporó `python-dotenv` para cargar `.env`
  al iniciar Django. `SECRET_KEY`, `DEBUG` y `ALLOWED_HOSTS` ya no están
  escritos en el código fuente, se leen desde variables de entorno.
- **Base de datos:** `DATABASES` apunta a PostgreSQL
  (`django.db.backends.postgresql`), usando `DB_NAME`, `DB_USER`,
  `DB_PASSWORD`, `DB_HOST` y `DB_PORT` desde `.env`. Ya no se usa SQLite.
- **Plantillas y estáticos:** `TEMPLATES['DIRS']` y `STATICFILES_DIRS` se
  configuraron para usar las carpetas `templates/` y `static/` creadas en la
  Etapa 1.
- **Localización:** `LANGUAGE_CODE = 'es-ar'` y
  `TIME_ZONE = 'America/Argentina/Buenos_Aires'`, alineado con la configuración
  regional del clúster de PostgreSQL instalado en la Etapa 1.

### Verificaciones realizadas

- `python manage.py check` → sin errores.
- `python manage.py migrate` → aplicó correctamente las migraciones base de
  Django (`admin`, `auth`, `contenttypes`, `sessions`) **contra
  PostgreSQL**, confirmado con `\dt` en `psql` (10 tablas creadas en
  `hospital_analytics_db`, sin generarse ningún `db.sqlite3`).
- `python manage.py runserver` → servidor de desarrollo probado, respondió
  `HTTP 200` con la página de bienvenida de Django en español
  (`lang="es-ar"`). El servidor de prueba fue detenido tras la verificación.

### Archivos creados/modificados en esta etapa

| Archivo | Cambio |
|---|---|
| `manage.py` | Generado por `django-admin startproject` |
| `config/settings.py` | Configurado con variables de entorno, PostgreSQL, templates/static, localización Argentina |
| `config/urls.py`, `config/wsgi.py`, `config/asgi.py` | Generados por defecto, sin cambios adicionales todavía |
| `requirements.txt` | Regenerado (sin cambios de versiones, ya incluía Django/psycopg/dotenv) |
| `README.md` | Actualizado con instrucciones para migrar y levantar el servidor |

Todavía no se crearon apps de dominio (`usuarios`, `sectores`, etc.) ni
modelos propios, conforme al plan por etapas.

## 7. Etapa 3 — Auditoría de PostgreSQL y autenticación nativa (completada)

### Auditoría de PostgreSQL (sin modificar nada existente)

- `listen_addresses = localhost`: el servidor **no** está expuesto a
  conexiones externas, solo a `127.0.0.1`/`::1`.
- `pg_hba.conf`: conexiones TCP locales exigen `scram-sha-256`; conexiones
  por socket Unix usan `peer`. No se detectaron reglas inseguras (`trust`).
- Rol `hospital_analytics`: `rolsuper=false`, `rolcreatedb=false`,
  `rolcreaterole=false`, `rolcanlogin=true` — privilegios mínimos, acordes a
  una aplicación (no es superusuario).
- Base `hospital_analytics_db`: su dueño (`owner`) es el rol
  `hospital_analytics`, correcto.
- Roles existentes en el clúster: únicamente `postgres` (superusuario de
  sistema) y `hospital_analytics`. No se crearon ni se eliminaron roles.
- `password_encryption = scram-sha-256` (valor seguro por defecto).
- No se recreó la base de datos, no se tocaron credenciales existentes, no
  se eliminaron tablas ni roles.

### Verificación de la configuración de Django

- `python manage.py check` → sin errores.
- Conexión real Django → PostgreSQL verificada por consulta directa
  (`current_user`, `current_database()`), confirmando que la app usa el rol
  `hospital_analytics` contra `hospital_analytics_db`.
- Variables ya gestionadas por `.env`: `SECRET_KEY`, `DEBUG`,
  `ALLOWED_HOSTS`, `DB_*`. Nada hardcodeado en el código.
- Middlewares de sesión, CSRF y autenticación ya estaban presentes desde la
  Etapa 2 (`SessionMiddleware`, `CsrfViewMiddleware`,
  `AuthenticationMiddleware`).
- Todas las migraciones (`admin`, `auth`, `contenttypes`, `sessions`)
  seguían aplicadas, sin pendientes.

### Usuario administrador `Agustin`

- Se verificó primero que **no existía** (idempotencia).
- La contraseña temporal solicitada originalmente (`1234`) fue **rechazada**
  por los validadores nativos de Django (muy corta, muy común, compuesta
  solo por dígitos). Conforme a la instrucción recibida, no se modificó
  `AUTH_PASSWORD_VALIDATORS` ni se desactivó la validación; se consultó al
  usuario, que optó por usar una contraseña temporal más fuerte en su lugar.
- Se creó el superusuario `Agustin` (`is_superuser=True`, `is_staff=True`,
  `is_active=True`) con una contraseña temporal que sí cumple los
  validadores. **La contraseña no se escribió en ningún archivo del
  proyecto, no se agregó a `.env`/`.env.example`, no quedó en ningún script
  permanente y no se incluye en este documento ni en Git.** Se comunicó una
  única vez por chat, con la recomendación de cambiarla en el primer inicio
  de sesión.
- Se volvió a ejecutar la verificación de existencia: confirmado que no se
  generaron duplicados (`count() == 1`).

### Interfaz de login (sistema nativo de Django)

- Se mantiene exclusivamente `django.contrib.auth` +
  `django.contrib.sessions` + `django.contrib.admin`. No se instaló ningún
  paquete externo de autenticación.
- `config/urls.py`: se agregaron `accounts/login/` y `accounts/logout/`
  usando `django.contrib.auth.views.LoginView`/`LogoutView` (vistas nativas).
- `config/settings.py`: se agregaron `LOGIN_URL`, `LOGIN_REDIRECT_URL`
  (`admin:index`) y `LOGOUT_REDIRECT_URL`.
- Se creó `templates/registration/login.html`: pantalla de login genérica,
  con el nombre "Hospital Analytics", campos de usuario/contraseña, botón de
  envío y mensajes de error claros.
- Se creó `templates/admin/login.html`, que **sobrescribe la plantilla
  nativa** que usa el panel de administración de Django
  (`/admin/login/`), reutilizando el mismo diseño y manteniendo intacta la
  lógica de autenticación original de Django (formulario, CSRF, manejo de
  errores, parámetro `next`).
- Se creó `static/css/login.css` con estilos básicos (sin Bootstrap ni
  frameworks adicionales).

### Pruebas realizadas (todas exitosas)

1. `python manage.py check` → sin errores.
2. Conexión Django ↔ PostgreSQL confirmada con el rol correcto.
3. Usuario `Agustin` existe, sin duplicados.
4. `is_superuser=True`, `is_staff=True`, `is_active=True`.
5. Login con credenciales incorrectas → `HTTP 200`, permanece en la página
   con mensaje de error claro ("nombre de usuario y contraseña correctos de
   una cuenta de staff...").
6. Login con credenciales correctas → `HTTP 302` redirige a `/admin/`.
7. Acceso a `/admin/` **sin** sesión iniciada → `HTTP 302` hacia
   `/admin/login/?next=/admin/` (ruta protegida, no accesible sin
   autenticación).
8. Acceso a `/admin/` **con** sesión iniciada → `HTTP 200`, muestra el
   panel con el usuario `Agustin` identificado.
9. Cierre de sesión (`POST /admin/logout/` con token CSRF) → `HTTP 302`,
   invalida la sesión; un acceso posterior a `/admin/` con la misma cookie
   vuelve a redirigir al login.
10. Archivo estático `static/css/login.css` servido correctamente
    (`HTTP 200`) en modo desarrollo.

Todas las pruebas se realizaron contra un servidor de desarrollo temporal
(`python manage.py runserver`), detenido al finalizar cada verificación.

### Archivos creados/modificados en esta etapa

| Archivo | Cambio |
|---|---|
| `config/settings.py` | Agregado `LOGIN_URL`, `LOGIN_REDIRECT_URL`, `LOGOUT_REDIRECT_URL` |
| `config/urls.py` | Agregadas rutas `accounts/login/` y `accounts/logout/` |
| `templates/registration/login.html` | Nueva plantilla de login genérica |
| `templates/admin/login.html` | Nueva plantilla que sobrescribe el login nativo del admin |
| `static/css/login.css` | Nuevos estilos básicos para las pantallas de login |
| `README.md` | Nueva sección de respaldo/restauración (`pg_dump`/`pg_restore`) y de autenticación |

No se crearon apps de dominio, modelos hospitalarios, ni se importaron
archivos Excel. No se realizó ningún commit ni se subió nada a GitHub.

## 8. Estado actual / pendiente

- Etapa 1 (preparación del entorno) **completa y verificada**.
- Etapa 2 (creación del proyecto Django) **completa y verificada**.
- Etapa 3 (auditoría de PostgreSQL + autenticación nativa) **completa y
  verificada**.
- Pendiente: decidir si la próxima etapa es el catálogo de sectores o un
  endurecimiento adicional de la configuración antes de avanzar con los
  módulos funcionales.
- No se creó ningún modelo, app funcional ni modelo de datos propio del
  dominio todavía, conforme a lo acordado.
