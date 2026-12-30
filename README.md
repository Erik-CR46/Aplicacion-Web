# AutoGestión

AutoGestión es una aplicación web creada con Flask para gestionar vehículos de una cuenta y consultar un catálogo compartido.

Incluye autenticación, perfiles, roles de administrador y usuario, vehículos, marcas, ubicaciones, precios, combustible, etiquetas, archivos e imágenes, API REST y búsqueda dinámica del catálogo.

## Funciones principales

- Registrar usuarios e iniciar sesión.
- Crear, editar y eliminar vehículos propios.
- Consultar todos los vehículos desde el catálogo.
- Buscar por modelo o marca.
- Filtrar por marca, ubicación y rango de precios.
- Navegar entre páginas de resultados sin recargar la página.
- Administrar marcas, etiquetas y tipos de combustible.
- Cargar datos de demostración mediante una semilla.

## Tecnologías

| Tecnología | Uso |
|---|---|
| Python | Lógica del servidor |
| Flask | Rutas, sesiones y respuestas HTTP |
| Flask-SQLAlchemy / SQLAlchemy | Acceso a la base de datos |
| SQLite | Base de datos local predeterminada |
| Flask-Migrate / Alembic | Migraciones de tablas |
| Flask-Login | Inicio y cierre de sesión |
| Flask-WTF / WTForms | Formularios y validación |
| Flask-JWT-Extended | Tokens JWT de la API |
| Jinja | Plantillas HTML |
| Bootstrap | Diseño visual |
| JavaScript | Búsqueda asincrónica y actualización del DOM |
| Fetch API | Solicitudes HTTP desde el navegador |

## Ejecución en Windows

Desde PowerShell, dentro de la carpeta del proyecto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
flask db upgrade
flask seed-demo
python run.py
```

Abre `http://localhost:5000/tasks/catalog`.

Si ya creaste el entorno virtual, solo tendrás que activarlo:

```powershell
.\.venv\Scripts\Activate.ps1
python run.py
```

## Datos de demostración

El comando `flask seed-demo` crea o reutiliza datos de ejemplo:

- Roles `admin` y `user`.
- Usuario `admin`.
- Usuarios `user1` y `user2`.
- Marcas, tipos de combustible y etiquetas.
- Diez vehículos asociados a cada usuario.
- Una imagen SVG de demostración para cada vehículo.

Credenciales iniciales:

| Usuario | Contraseña |
|---|---|
| `admin` | `admin123` |
| `user1` | `user123` |
| `user2` | `user123` |

Estas contraseñas son públicas y solo deben usarse en desarrollo.

El comando no cambia contraseñas existentes. Puede ejecutarse varias veces sin duplicar los vehículos y usuarios demo.

## Requisitos previos

La semilla solo acepta una base SQLite local dentro de `instance/`.

Antes de ejecutar la semilla:

```powershell
flask db upgrade
```

Si aparecen tablas nuevas pendientes, primero aplica las migraciones.

Si ves el error de tablas inexistentes, ejecuta `flask db upgrade` y vuelve a intentar `flask seed-demo`.

## Base de datos

La configuración predeterminada está en `app/config.py`.

SQLite se utiliza por defecto mediante:

```text
instance/app.db
```

Para usar otra base, puedes configurar `DATABASE_URL` antes de arrancar la aplicación:

```powershell
$env:DATABASE_URL="sqlite:///C:/ruta/app.db"
python run.py
```

La semilla no permitirá guardar datos demo en una base MySQL o SQLite fuera de `instance/`.

## Comandos útiles

Ejecutar la aplicación:

```powershell
python run.py
```

Verificar las rutas:

```powershell
flask routes
```

Aplicar migraciones:

```powershell
flask db upgrade
```

Crear una nueva migración después de cambiar modelos:

```powershell
flask db migrate -m "descripcion del cambio"
flask db upgrade
```

Ejecutar pruebas:

```powershell
python -m pytest
```

Cargar datos demo:

```powershell
flask seed-demo
```

## Rutas principales

| Ruta | Método | Uso |
|---|---|---|
| `/tasks/` | GET | Vehículos del usuario |
| `/tasks/catalog` | GET | Catálogo completo |
| `/tasks/catalog/search` | GET | Catálogo filtrado en formato JSON |
| `/tasks/create` | GET, POST | Crear un vehículo |
| `/tasks/update/<id>` | GET, POST | Editar un vehículo |
| `/tasks/delete/<id>` | GET | Eliminar un vehículo |
| `/tasks/admin_panel` | GET | Administración |
| `/login` | GET, POST | Iniciar sesión |
| `/register` | GET, POST | Crear una cuenta |
| `/logout` | GET | Cerrar sesión |

## Flujo del buscador dinámico

1. Jinja dibuja el formulario y las tarjetas iniciales desde `app/templates/dashboard/tasks/index.html`.
2. La plantilla carga `app/assets/catalog.js`.
3. JavaScript lee los controles por su `id`.
4. Al cambiar un control, JavaScript crea parámetros como `q`, `brand_id`, `place`, `min_price` y `max_price`.
5. `fetch()` solicita `/tasks/catalog/search` sin recargar la página.
6. `catalog_search()` en `app/tasks/controllers.py` convierte los parámetros a valores Python y aplica filtros SQLAlchemy.
7. Flask devuelve `jsonify({...})`, que convierte el resultado a JSON.
8. `catalog.js` interpreta el JSON y reemplaza las tarjetas y la paginación.

### Ejemplo de búsqueda

```text
/tasks/catalog/search?q=Demo&brand_id=1&place=Madrid&min_price=10000&max_price=30000&page=1
```

- `q`: texto buscado en modelo o marca.
- `brand_id`: identificador de marca.
- `place`: ubicación exacta.
- `min_price`: precio mínimo.
- `max_price`: precio máximo.
- `page`: página solicitada.

## Estructura

```text
Aplicacion-Web/
├── app/
│   ├── assets/                 CSS e JavaScript
│   ├── auth/                   Usuarios, roles y perfil
│   ├── api/                    Recursos REST
│   ├── tasks/                  Vehículos y catálogo
│   ├── templates/              Plantillas Jinja
│   └── tests/                  Pruebas pytest
├── documentacion/
│   └── guia-facil.md
├── migrations/                 Migraciones de base de datos
├── instance/                   Base SQLite local y archivos
├── app/demo_seed.py            Datos de demostración
├── run.py                      Arranque del servidor
├── requirements.txt
└── README.md
```

## Documentación de estudio

La guía detallada está en [documentacion/guia-facil.md](documentacion/guia-facil.md).
