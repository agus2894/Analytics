# Hospital Analytics

Plataforma web para centralizar, consolidar y analizar indicadores estadísticos
hospitalarios agregados (Terapia Intensiva, Unidad Coronaria, Internación
general, Cuidados mínimos, Maternidad y otros sectores).

> **Importante:** este sistema registra únicamente datos numéricos agregados.
> No almacena evoluciones clínicas ni información identificable de pacientes.
> El registro manual en Excel que utilizan actualmente los referentes
> hospitalarios continúa funcionando de manera independiente.

## Estado del proyecto

En desarrollo, por etapas verificables. El detalle de cada etapa (incluyendo
las pruebas realizadas) se documenta en `Recorrido.md`, una bitácora interna
del equipo que **no se versiona** (ver `.gitignore`): si no la tenés
localmente, pedila al resto del equipo.

## Tecnologías

- Backend: Python 3.13 + Django 5.2 (LTS)
- Base de datos: PostgreSQL 17
- Driver de base de datos: psycopg 3
- Frontend: HTML5, CSS3, Bootstrap
- Variables de entorno: python-dotenv
- Análisis y visualización: Power BI (integración futura)

## Estructura del repositorio

```text
Analytics/
├── .venv/              # Entorno virtual (no versionado)
├── .env                # Variables de entorno locales (no versionado)
├── .env.example        # Plantilla de variables de entorno
├── .gitignore
├── README.md
├── Recorrido.md         # Bitácora de avance del proyecto (no versionada)
├── requirements.txt
├── manage.py
├── config/               # Configuración principal de Django (settings, urls, wsgi/asgi)
├── usuarios/             # Autenticación y gestión de usuarios
├── sectores/             # Catálogo de sectores hospitalarios
├── registros/            # Registros diarios por sector
├── indicadores/          # Catálogo y valores de indicadores
├── movimientos/          # Gestión de pases entre servicios
├── reportes/             # Historial de modificaciones y reportes
├── dashboard/            # Visualización de indicadores
├── templates/            # Plantillas HTML compartidas
└── static/               # Archivos estáticos compartidos (CSS, JS)
```

Las aplicaciones Django propias del dominio (`usuarios`, `sectores`,
`registros`, etc.) todavía no existen; se crearán progresivamente, en las
etapas correspondientes del plan de trabajo.

## Requisitos previos

- Python 3.13+
- PostgreSQL 17 (servidor y cliente `psql`)
- Git

## Preparación del entorno

```bash
# Crear y activar el entorno virtual
python3 -m venv .venv
source .venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

## Base de datos de desarrollo

Se utiliza una base de datos PostgreSQL local con un rol dedicado (no se usa
el superusuario `postgres` desde la aplicación). Las credenciales se gestionan
mediante variables de entorno en el archivo `.env` (no versionado); ver
`.env.example` como referencia de las variables requeridas.

- Base de datos: `hospital_analytics_db`
- Rol de aplicación: `hospital_analytics`

## Respaldo y restauración de PostgreSQL

Respaldo (no pide contraseña en texto plano si se usa `.pgpass` o variable
`PGPASSWORD` en una sesión local, nunca en comandos guardados en archivos
versionados):

```bash
pg_dump -h 127.0.0.1 -U hospital_analytics -d hospital_analytics_db \
  -F c -f respaldo_hospital_analytics_$(date +%Y%m%d_%H%M%S).dump
```

Restauración (sobre una base vacía o nueva; revisar siempre el destino antes
de ejecutar, ya que sobrescribe datos):

```bash
pg_restore -h 127.0.0.1 -U hospital_analytics -d hospital_analytics_db \
  --clean --if-exists respaldo_hospital_analytics_AAAAMMDD_HHMMSS.dump
```

Los archivos `*.dump`, `*.sql` y `*.backup` están excluidos en `.gitignore`:
nunca deben subirse al repositorio.

## Variables de entorno

Copiar `.env.example` a `.env` y completar los valores reales:

```bash
cp .env.example .env
```

El archivo `.env` nunca debe subirse al repositorio.

## Ejecutar el proyecto Django

Con el entorno virtual activado y el archivo `.env` configurado:

```bash
# Aplicar migraciones (crea las tablas base de Django en PostgreSQL)
python manage.py migrate

# Levantar el servidor de desarrollo
python manage.py runserver
```

La aplicación quedará disponible en `http://127.0.0.1:8000/`.

## Autenticación

Se utiliza exclusivamente el sistema nativo de Django (`django.contrib.auth`
+ `django.contrib.sessions`), sin paquetes externos ni modelo de usuario
personalizado.

- `/admin/` — Panel de administración de Django. Si no hay sesión iniciada,
  redirige a una pantalla de login propia con la identidad de
  "Hospital Analytics" (plantilla `templates/admin/login.html`).
- `/accounts/login/` — Pantalla de login genérica equivalente, reutilizable
  para futuras vistas fuera del admin.
- `/accounts/logout/` — Cierre de sesión (requiere `POST`, igual que
  `/admin/logout/`).

El primer superusuario (`Agustin`) se crea una única vez, de forma manual y
local, vía `python manage.py shell` o `python manage.py createsuperuser`. No
existe ningún script versionado que contenga contraseñas.

## Próximos pasos

El detalle de lo realizado en cada etapa (y las pruebas ejecutadas) está en
`Recorrido.md` (bitácora interna, no versionada). Etapas pendientes:
registros diarios, indicadores, pases, historial/reportes, dashboard e
integración con Power BI.
# Analytics
