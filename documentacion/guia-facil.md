# AutoGestión explicado fácil

Esta guía cuenta cómo funciona la aplicación paso a paso y qué papel tiene cada archivo. Está escrita para poder seguir el recorrido aunque todavía estés aprendiendo a programar.

## 1. La idea en una frase

Una persona abre una página, Flask recibe lo que ha pedido, comprueba los datos, consulta o cambia la base de datos y devuelve una página HTML.

Piensa en una gestoría de coches:

| En la aplicación | En la gestoría |
|---|---|
| Navegador | La persona que llega al mostrador |
| Ruta o endpoint | La ventanilla a la que se dirige |
| Controlador | La persona que atiende y decide qué hacer |
| Formulario | El papel que rellena la persona |
| Operaciones | El trabajo que se hace con esos datos |
| Modelo y base de datos | El archivador donde se guardan coches y usuarios |
| Plantilla HTML | La página que se entrega al final |

El recorrido habitual es:

```text
Navegador -> ruta de Flask -> controlador -> formulario (si hay uno)
          -> operaciones -> modelos/base de datos -> plantilla HTML -> navegador
```

No todas las peticiones usan todas las piezas. Por ejemplo, una página que solo muestra el catálogo no necesita un formulario.

## 2. Cómo se arranca

1. `run.py` importa la aplicación `app`.
2. `app/__init__.py` crea Flask, conecta la base de datos e instala las herramientas de la aplicación.
3. En ese mismo archivo se conectan las rutas de autenticación (`authRoute`) y las rutas de coches (`taskRoute`).
4. `python run.py` inicia el servidor local.

En Windows, desde la carpeta del proyecto:

```powershell
.\.venv\Scripts\Activate.ps1
flask db upgrade
flask seed-demo
python run.py
```

La página de coches está en `http://localhost:5000/tasks/`. La dirección `/` responde actualmente con un pequeño mensaje JSON de prueba.

`flask seed-demo` prepara los roles `admin` y `user`, las cuentas `admin`, `user1` y `user2`, datos de marcas/combustibles/etiquetas y 10 coches ilustrados por cuenta. Las ilustraciones SVG se generan en la carpeta de subidas local. El comando se puede repetir sin duplicar los roles, cuentas ni coches demo.

En una base nueva, las contraseñas iniciales son `admin123` para `admin` y `user123` para `user1` y `user2`. Son credenciales públicas solo para desarrollo. Si esas cuentas ya existían, el comando conserva sus contraseñas.

El comando se niega a trabajar con MySQL, con una SQLite en memoria o con una base de datos que no esté dentro de `instance/`. Así se evita llenar por accidente una base remota con las cuentas y coches de demostración.

La configuración principal está en [app/config.py](../app/config.py). Por defecto se usa SQLite y el archivo de base de datos es `instance/app.db`. Si existe la variable `DATABASE_URL`, la aplicación usa esa dirección en vez de la de SQLite.

`flask db upgrade` aplica los cambios de estructura guardados en `migrations/`. No borra ni vuelve a crear toda la base de datos: aplica las migraciones pendientes.

## 3. Qué herramientas se usan

- **Python**: el lenguaje con el que se ejecuta el servidor.
- **Flask**: recibe las visitas del navegador y decide qué función atenderá cada URL.
- **Blueprints**: grupos de rutas. `authRoute` reúne las páginas de usuario y `taskRoute` las de coches.
- **Flask-SQLAlchemy / SQLAlchemy**: permite trabajar con tablas mediante objetos Python, en vez de escribir SQL para cada operación.
- **SQLite**: la base de datos local predeterminada.
- **Flask-Migrate / Alembic**: guarda y aplica cambios de estructura de la base de datos.
- **Flask-WTF / WTForms**: construye formularios y revisa los datos que se envían. También incluye protección CSRF para formularios.
- **Flask-Login**: recuerda qué usuario ha iniciado sesión.
- **Flask-JWT-Extended**: emite y comprueba tokens para algunas rutas de la API.
- **Flask-RESTful**: organiza algunas rutas de API como recursos con métodos GET, POST, PUT y DELETE.
- **Jinja**: convierte las plantillas HTML en páginas con datos reales. `{{ ... }}` muestra datos y `{% ... %}` ejecuta condiciones o bucles.
- **Flask-Babel**: elige textos en español o inglés.
- **Flask-Caching**: guarda temporalmente algunas listas de opciones, como marcas y combustibles.
- **Bootstrap**: aporta estilos y diseño adaptable a pantallas pequeñas. Los estilos propios están en `app/assets/dashboard.css`.

## 4. Registro e inicio de sesión

### Crear una cuenta

1. El formulario de registro aparece en [app/templates/user/index.html](../app/templates/user/index.html).
2. El navegador envía los campos a `/register`.
3. La función `register()` de [app/auth/controllers.py](../app/auth/controllers.py) recibe la petición y usa `RegisterForm`, definido en [app/auth/forms.py](../app/auth/forms.py), para comprobar los datos.
4. El controlador revisa que no exista ya el mismo nombre de usuario o correo.
5. `User(username, password)`, definido en [app/auth/models.py](../app/auth/models.py), guarda la contraseña como hash. No se guarda la contraseña escrita tal cual.
6. El registro asigna el rol cuyo nombre es `user` a la cuenta nueva.
7. SQLAlchemy guarda el usuario y el navegador vuelve a la página de inicio de sesión.

La base de datos debe tener creado el rol `user`; si no existe, la búsqueda del registro fallará. El formulario público no debe permitir elegir `admin`.

### Iniciar sesión

1. El formulario manda el usuario y la contraseña a `/login`.
2. `authenticate()` en [app/auth/helpers.py](../app/auth/helpers.py) busca la cuenta y comprueba su contraseña con el hash.
3. Si coinciden, Flask-Login inicia la sesión.
4. En las siguientes visitas, `load_user()` recupera la cuenta usando su ID. Esta función está en `app/auth/controllers.py`.
5. Si los datos no coinciden, el controlador vuelve a mostrar el formulario con un mensaje.

`/logout` cierra la sesión.

## 5. Cómo se guardan los datos

Los modelos son como los planos de las fichas que se guardan en el archivador. Están principalmente en [app/tasks/models.py](../app/tasks/models.py) y [app/auth/models.py](../app/auth/models.py).

| Modelo | Qué representa |
|---|---|
| `User` | Una cuenta de usuario. Incluye nombre, correo, contraseña cifrada y `role_id`. |
| `Roles` | Un rol, como `admin` o `user`. |
| `Task` | Un coche. Aunque la clase se llame `Task`, la tabla real se llama `coches`. Guarda marca, combustible, precio y propietario (`user_id`). |
| `Brand` | Una marca, como Toyota. |
| `Tag` | Una etiqueta que se puede asociar a coches. |
| `Gasoline` | Un tipo de combustible. |
| `Document` | Los datos de un archivo subido. Su tabla se llama `files`. |
| `Address` | Una dirección asociada a una cuenta. |
| `SocialNetwork` y `UserSocialNetwork` | La estructura para redes sociales de los usuarios. |

Un coche guarda `user_id`: ese número indica quién lo creó. También guarda `brand_id` y `gasoline_type_id`, que apuntan a las tablas de marcas y combustibles. Las etiquetas se conectan a los coches mediante la tabla intermedia `task_tags`.

No hay actualmente un modelo `Category` ni un campo específico como `is_for_sale`. Por eso el panel cuenta los coches del catálogo, pero la base de datos no distingue por sí sola un coche “en venta” de otro estado.

## 6. Recorrido de un coche

### Ver “Tus coches”

1. El navegador pide `/tasks/`.
2. La ruta `index()` de [app/tasks/controllers.py](../app/tasks/controllers.py) obtiene el ID de la persona conectada.
3. Llama a `operations.pagination(..., user_id=current_user.id)` en [app/tasks/operations.py](../app/tasks/operations.py).
4. Esa función filtra los coches por `user_id` y después los divide en páginas.
5. La plantilla `app/templates/dashboard/tasks/index.html` recorre `task_list` y dibuja una tarjeta por coche.

### Ver el catálogo

1. El navegador pide `/tasks/catalog`.
2. La función `catalog()` llama a `operations.pagination()` sin `user_id`.
3. Sin ese filtro, la consulta incluye todos los coches.
4. Se reutiliza la misma plantilla; `catalog_page=True` solo cambia el título y algunos textos.

`page=request.args.get('page', 1, type=int)` mira la URL. Por ejemplo, `/tasks/catalog?page=2` pide la segunda página. La paginación organiza los resultados; no es el nombre de una página HTML.

### Añadir un coche

1. Se abre `/tasks/create` y `create.html` muestra el formulario común `_form.html`.
2. `Task` en `app/tasks/forms.py` valida los campos.
3. El controlador prepara las opciones de marca y combustible.
4. Al enviar un formulario válido, `operations.create()` crea el modelo `Task`.
5. La operación asigna `current_user.id` como propietario, guarda el coche y vuelve a “Tus coches”.

### Editar, borrar y usar etiquetas

`update()` carga el coche por su ID y llama a `can_manage_task()`. Esa función permite la acción si la persona conectada es propietaria o tiene rol admin. La misma comprobación se usa en las rutas para borrar y añadir o quitar etiquetas.

Al borrar un coche, el controlador también procesa su documento asociado. Los formularios para añadir/quitar etiquetas están en `app/templates/dashboard/tasks/tag/`.

## 7. Roles y administrador

`User.role_id` apunta a una fila de `Roles`. La relación Python se llama `User.role` (singular).

`admin_required`, en [app/util/decorators.py](../app/util/decorators.py), es un guardia en la puerta:

1. Si no hay sesión iniciada, Flask-Login pide iniciar sesión.
2. Si hay sesión, comprueba que `current_user.role.name` sea `admin`.
3. Si no lo es, responde con acceso denegado (403).

La barra de navegación puede ocultar el enlace de administración a usuarios normales, pero eso solo cambia lo que se ve. La ruta también debe usar `@admin_required`.

### Estado actual del panel admin

El panel tiene una página de administración en `app/templates/dashboard/admin_panel.html`:

1. Al entrar por `GET /tasks/admin_panel`, `admin_panel()` consulta usuarios, coches, marcas, etiquetas y combustibles, y prepara sus formularios.
2. Cada botón **Añadir** envía un `POST` a su propia ruta. El formulario incluye un token CSRF.
3. `_submit_admin_name_form()` comprueba el formulario y llama a la operación correspondiente (`add_brandDB()`, `add_tagDB()` o `add_gasolineDB()`).
4. Después muestra un aviso y redirige al panel, que vuelve a consultar los datos.
5. Cada botón **Borrar** manda el ID del elemento a una ruta `POST`. `_delete_admin_item()` valida el formulario y llama a la operación de borrado.
6. Las operaciones impiden borrar marcas, etiquetas o combustibles que estén asociados a coches, para no dejar relaciones rotas.

Las rutas del panel están protegidas con `@admin_required`. No hay todavía un modelo `Category`; las categorías no forman parte de este panel.

## 8. Perfil e idioma

- `/user/profile` muestra la información de la cuenta en `app/templates/user/profile.html`.
- `/user/profile_edit` muestra y guarda cambios usando formularios de `app/auth/forms.py` y la función `update()` de `app/auth/operations.py`.
- Las fotos se limitan a PNG, JPG o GIF. Se les da un nombre aleatorio y se guardan en la carpeta de subidas configurada.
- `/lang` cambia el idioma guardado del usuario.
- `get_locale()` en `app/__init__.py` usa el idioma de la cuenta; si no hay sesión, mira el idioma preferido del navegador.

## 9. APIs: puertas para otros programas

Una API permite pedir datos sin abrir las páginas HTML. Las rutas se conectan en `app/__init__.py`.

| Ruta | Para qué sirve |
|---|---|
| `POST /user/api` | Recibe credenciales JSON y, si son válidas, devuelve un token JWT. |
| `/api/task` | Consulta o modifica coches usando `app/api/task.py`. |
| `/api/task/<page>/<per_page>` | Devuelve una página de coches. |
| `/api/brand` | Consulta o modifica marcas con `app/api/brands_arg.py`. |
| `/api/tag` | Consulta o modifica etiquetas con `app/api/tags_args.py`. |

**Importante:** proteger una página HTML no protege automáticamente la API. En el código actual algunos GET de coches exigen JWT, pero las operaciones de escritura de las APIs de coches, marcas y tags no aplican el mismo control de rol/propietario que las rutas web. No uses las restricciones del panel como prueba de que esas APIs están protegidas.

## 10. Qué significa cada palabra

- **Ruta**: una dirección, por ejemplo `/tasks/catalog`.
- **Endpoint**: el nombre interno de la función de una ruta, por ejemplo `tasks.catalog`.
- **`url_for(...)`**: le pide a Flask que encuentre la dirección de una función por su endpoint.
- **GET**: pedir que te enseñen una página o unos datos.
- **POST**: enviar datos para crear o cambiar algo.
- **Controlador**: la función que recibe la visita y organiza el trabajo.
- **Formulario**: recoge datos y revisa que tengan el formato esperado.
- **Operación**: función que consulta o cambia la base de datos.
- **Modelo**: plano que describe una tabla.
- **Migración**: receta para cambiar tablas sin reconstruir toda la base de datos.
- **Decorador**: una capa que comprueba algo antes de dejar ejecutar una función, como revisar si eres admin.
- **Paginación**: repartir muchos resultados en páginas pequeñas.
- **`render_template`**: prepara una plantilla HTML con datos.
- **`redirect`**: indica al navegador que visite otra ruta.

## 11. Cómo seguir una acción tú mismo

Si algo no funciona, sigue el recorrido en este orden:

1. Busca el botón en `app/templates/`.
2. Mira el `action` del formulario o el `href` del enlace.
3. Busca ese `url_for('...')` en `app/tasks/controllers.py` o `app/auth/controllers.py`.
4. Comprueba qué formulario crea y qué datos recibe.
5. Sigue la llamada `operations.algo(...)` hasta `app/tasks/operations.py` o `app/auth/operations.py`.
6. Mira qué modelo cambia y qué tabla representa.
7. Comprueba qué plantilla se devuelve o a qué ruta redirige.

Ejemplo: botón “Añadir marca” -> `action` del formulario -> ruta POST de marcas -> validar formulario -> operación de insertar -> tabla `brands` -> redirección al panel.

## 12. Pruebas y cambios en la base de datos

Las pruebas viven en `app/tests/` y se pueden ejecutar con:

```powershell
python -m pytest
```

Al cambiar modelos, genera y revisa una migración antes de aplicarla:

```powershell
flask db migrate -m "describe el cambio"
flask db upgrade
```

Una migración nueva es como una receta de reparación: conviene leerla antes de ejecutarla, especialmente si la base ya tiene usuarios o coches.

La migración `migrations/versions/b4c99d3537a0_add_role_to_users.py` crea la tabla de roles y añade `role_id` a usuarios. La migración no crea por sí sola las filas `admin` y `user`: esos roles deben existir en la base de datos antes de registrar usuarios.

## 13. Mapa de ficheros

| Archivo o carpeta | Para qué sirve |
|---|---|
| `run.py` | Arranca el servidor de Flask. |
| `app/__init__.py` | Construye la aplicación, conecta extensiones y registra las rutas de web y API. |
| `app/config.py` | Configura base de datos, idiomas, carpeta de archivos y extensiones de imagen permitidas. |
| `app/auth/controllers.py` | Atiende registro, inicio/cierre de sesión, perfil, idioma y emisión de JWT. |
| `app/auth/forms.py` | Define los formularios de cuenta, acceso, perfil y cambio de idioma. |
| `app/auth/helpers.py` | Busca una cuenta y compara la contraseña durante la autenticación. |
| `app/auth/models.py` | Define usuarios, roles, direcciones y redes sociales. |
| `app/auth/operations.py` | Actualiza datos de usuario, dirección, contraseña y archivos de perfil. |
| `app/tasks/controllers.py` | Recibe las peticiones de coches, catálogo, etiquetas y panel admin. |
| `app/tasks/forms.py` | Define formularios para coches, marcas, etiquetas, combustibles y borrados. |
| `app/tasks/models.py` | Define coches, marcas, etiquetas, combustibles y archivos. |
| `app/tasks/operations.py` | Lee y cambia coches y los elementos del catálogo. |
| `app/util/decorators.py` | Contiene `admin_required`, el control de acceso para rutas admin. |
| `app/api/` | Contiene las rutas REST de coches, marcas y etiquetas. |
| `app/templates/dashboard/base.html` | Es el marco común del panel: barra de navegación, avisos y espacio para el contenido de cada página. |
| `app/templates/dashboard/tasks/index.html` | Dibuja las tarjetas de “Tus coches” o del catálogo. |
| `app/templates/dashboard/tasks/create.html` y `_form.html` | Presentan el formulario para crear un coche. `_form.html` también se reutiliza al editar. |
| `app/templates/dashboard/tasks/update.html` | Muestra el formulario de edición, el archivo actual y los controles de etiquetas. |
| `app/templates/dashboard/admin_panel.html` | Presenta los recuentos y los formularios para administrar el catálogo. |
| `app/templates/user/index.html` | Presenta juntos los formularios de inicio de sesión y registro. |
| `app/templates/user/profile.html` y `profile_edit.html` | Muestran y editan los datos del perfil. |
| `app/templates/dashboard/tasks/tag/` | Fragmentos HTML incluidos en la página de edición para añadir o quitar etiquetas. |
| `app/assets/dashboard.css` | Estilos del panel, tarjetas de coches y panel admin. |
| `app/assets/user/` y `app/assets/bootstrap/` | Estilos y JavaScript de acceso; archivos de Bootstrap incluidos en el proyecto. |
| `translations/` y `babel.cfg` | Traducciones y configuración para extraer textos traducibles. |
| `migrations/` | Guarda las recetas para actualizar la estructura de la base de datos. |
| `instance/app.db` | Base de datos SQLite local predeterminada. |
| `app/tests/` | Pruebas automatizadas del proyecto. |
| `requirements.txt` | Lista de bibliotecas de Python que necesita el proyecto. |

## 14. Funciones importantes del código nuevo

- `can_manage_task(task)`, en `app/tasks/controllers.py`: permite administrar un coche si la persona es su propietaria o es admin.
- `admin_required(view)`, en `app/util/decorators.py`: deja pasar a una ruta solo a una persona con sesión y rol admin.
- `admin_panel()`: prepara las listas y los recuentos para la pantalla del panel.
- `_submit_admin_name_form(...)`: reutiliza la validación y el guardado para los formularios de marcas, tags y combustibles.
- `admin_add_brand()`, `admin_add_tag()` y `admin_add_gasoline_type()`: reciben los POST de los tres formularios de alta.
- `_delete_admin_item(...)`: valida el formulario de borrado, muestra si tuvo éxito y avisa si el elemento sigue usado.
- `admin_delete_brand()`, `admin_delete_tag()` y `admin_delete_gasoline_type()`: conectan los botones de borrado con sus operaciones.
- `add_brandDB()`, `add_tagDB()` y `add_gasolineDB()`, en `app/tasks/operations.py`: crean esas filas en la base de datos.
- `delete_brandDB()`, `delete_tagDB()` y `delete_gasolineDB()`: buscan el elemento y solo lo eliminan cuando ningún coche lo utiliza.
- `pagination(..., user_id=None)`: divide resultados en páginas; si recibe `user_id`, primero deja solo los coches de esa persona.
