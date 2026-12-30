// Una función flecha encerrada entre paréntesis y seguida de (); se ejecuta inmediatamente.
// Equivale a una función principal que arranca al cargar el navegador.
// Las variables creadas dentro quedan aisladas y no se mezclan con otros archivos JavaScript.
(() => {
    // document representa todo el documento HTML que el navegador ha cargado.
    // querySelector() busca el primer elemento que coincide con un selector CSS.
    // '#catalog-filters' selecciona el elemento que tiene id="catalog-filters".
    // El elemento debe existir en app/templates/dashboard/tasks/index.html.
    // En JavaScript const crea una referencia cuyo destino no se cambia después.
    // Es parecido a una variable de Python, pero no permite reasignar este nombre.
    const form = document.querySelector('#catalog-filters');

    // Comprueba si el formulario fue encontrado.
    // !form significa "si form no contiene un elemento".
    // ! es el operador lógico NOT; invierte verdadero a falso y falso a verdadero.
    if (!form) {
        // Si el script se carga en otra página que no contiene el buscador,
        // detenemos la función para evitar buscar elementos inexistentes.
        // return termina la función, como la instrucción de salida de una función Python.
        return;
    }

    // En las siguientes líneas se guardan referencias a elementos concretos del HTML.
    // Cada querySelector recibe un selector de id comenzado por #.
    // Los valores se reutilizarán sin tener que buscar los elementos nuevamente.
    const resultsContainer = document.querySelector('#catalog-results');
    const paginationContainer = document.querySelector('#catalog-pagination');
    const status = document.querySelector('#catalog-status');
    const queryInput = document.querySelector('#catalog-query');
    const brandSelect = document.querySelector('#catalog-brand');
    const placeSelect = document.querySelector('#catalog-place');
    const minPriceInput = document.querySelector('#catalog-min-price');
    const maxPriceInput = document.querySelector('#catalog-max-price');
    const minPriceLabel = document.querySelector('#catalog-min-value');
    const maxPriceLabel = document.querySelector('#catalog-max-value');

    // let declara una variable cuyo valor sí puede cambiar durante el programa.
    // filtersInitialized indica si initializeFilters() ya cargó marcas y ubicaciones.
    // false significa que todavía no se han cargado.
    let filtersInitialized = false;

    // let permite cambiar maxPrice después de recibir el máximo real desde Flask.
    // Al comenzar no conocemos ese máximo, así que usamos 0.
    let maxPrice = 0;

    // searchTimer guardará el identificador de un temporizador.
    // No tiene valor inicial; JavaScript le asignará uno al programar la búsqueda.
    let searchTimer;

    // requestController guardará el objeto que permite cancelar una petición fetch.
    // Tampoco tiene valor inicial hasta que loadResults() cree el primer controlador.
    let requestController;

    // function declara una función con nombre reutilizable.
    // formatPrice recibe un único dato llamado value.
    // Es similar a def formatPrice(value): en Python.
    function formatPrice(value) {
        // new crea una instancia de Intl.NumberFormat.
        // Intl es una herramienta incluida en el navegador para formatos regionales.
        // NumberFormat configura el formato de números.
        // .format(value) convierte el dato value en texto con separadores regionales.
        // return entrega ese texto a quien llamó a formatPrice().
        return new Intl.NumberFormat().format(value);
    }

    // Declara una función que actualiza los textos visibles junto a los deslizadores.
    // No recibe parámetros porque lee directamente las variables declaradas arriba.
    function updatePriceLabels() {
        // minPriceInput es el elemento input cuyo id es catalog-min-price.
        // .value obtiene el número seleccionado actualmente en el deslizador.
        // formatPrice() convierte ese número a texto legible.
        // minPriceLabel es el elemento output cuyo id es catalog-min-value.
        // .textContent cambia el texto visible dentro de ese elemento.
        minPriceLabel.textContent = formatPrice(minPriceInput.value);

        // Hace lo mismo con el precio máximo.
        // maxPriceInput.value contiene el valor actual del segundo deslizador.
        // maxPriceLabel.textContent reemplaza el texto mostrado junto al máximo.
        maxPriceLabel.textContent = formatPrice(maxPriceInput.value);
    }

    // Declara initializeFilters(), que configura los selectores y deslizadores.
    // data es el objeto JavaScript obtenido al convertir el JSON de Flask.
    // En Python sería parecido a recibir un diccionario.
    function initializeFilters(data) {
        // new Option crea una opción para un elemento <select>.
        // El primer argumento será el texto visible.
        // El segundo argumento será el valor guardado por el select.
        // Esta opción permite volver a seleccionar todas las marcas.
        const allBrands = new Option('Todas las marcas', '');

        // Crea la opción inicial del selector de ubicaciones.
        // value vacío indica que no se aplicará ningún filtro de ubicación.
        const allPlaces = new Option('Todas las ubicaciones', '');

        // replaceChildren() elimina todas las opciones existentes y añade allBrands.
        // Así se evita conservar opciones viejas si la función se ejecutara otra vez.
        brandSelect.replaceChildren(allBrands);

        // Reemplaza las opciones antiguas del selector de ubicación.
        // allPlaces queda como única opción inicial.
        placeSelect.replaceChildren(allPlaces);

        // data.options es la propiedad options del objeto JSON enviado por Flask.
        // .brands accede a la lista de marcas dentro de options.
        // forEach() ejecuta la función situada después una vez por cada marca.
        // (brand) recibe la marca actual de cada vuelta, como la variable i de un for Python.
        data.options.brands.forEach((brand) => {
            // brand representa un objeto: un dato con propiedades name e id.
            // brand.name obtiene el nombre, como brand["name"] en Python.
            // brand.id obtiene el identificador, como brand["id"] en Python.
            // new Option crea una opción con nombre visible e id como valor.
            // brandSelect.add() incorpora esa opción al desplegable de marcas.
            brandSelect.add(new Option(brand.name, brand.id));
        });

        // data.options.places contiene la lista de ubicaciones distintas devuelta por Flask.
        // forEach() recorre esa lista y ejecuta el bloque por cada ubicación.
        data.options.places.forEach((place) => {
            // place es el texto de la ubicación actual.
            // Se usa igual como texto visible y como valor enviado al servidor.
            // placeSelect.add() añade la opción al elemento <select>.
            placeSelect.add(new Option(place, place));
        });

        // data.price_bounds accede al objeto que contiene los límites de precio.
        // .max obtiene el precio máximo.
        // Number() convierte el dato recibido a un número JavaScript.
        // || significa "o": si el valor anterior es falsy, se usa el 0 de la derecha.
        // 0 es un valor falsy; otros valores falsy en JavaScript son null y undefined.
        maxPrice = Number(data.price_bounds.max) || 0;

        // .max establece el atributo máximo del primer input range.
        // String() convierte el número maxPrice a texto.
        // Los atributos HTML se representan y modifican como texto.
        minPriceInput.max = String(maxPrice);

        // Establece el mismo límite superior en el deslizador máximo.
        maxPriceInput.max = String(maxPrice);

        // Asigna el valor mínimo inicial al deslizador mínimo.
        // El 0 se escribe como texto porque .value recibe una cadena HTML.
        minPriceInput.value = '0';

        // Coloca el deslizador máximo al precio máximo recibido desde Flask.
        maxPriceInput.value = String(maxPrice);

        // === significa igualdad estricta.
        // Compara valor y tipo sin permitir conversiones automáticas.
        // maxPrice === 0 es verdadero solo si maxPrice es exactamente el número cero.
        // .disabled activa o desactiva el elemento HTML.
        minPriceInput.disabled = maxPrice === 0;
        maxPriceInput.disabled = maxPrice === 0;

        // Muestra los valores iniciales de los deslizadores junto a sus etiquetas.
        updatePriceLabels();

        // Cambia el estado para indicar que las opciones ya fueron inicializadas.
        // Las próximas búsquedas no volverán a ejecutar initializeFilters().
        filtersInitialized = true;
    }

    // Declara una función que crea un enlace HTML <a>.
    // Recibe la URL, el texto visible y las clases CSS/Bootstrap.
    function createActionLink(url, label, className) {
        // document.createElement() crea un elemento HTML nuevo sin insertarlo aún en la página.
        // 'a' indica que el elemento creado será un enlace.
        const link = document.createElement('a');

        // href será la dirección a la que llevará el enlace.
        link.href = url;

        // className asigna las clases que Bootstrap o el CSS local aplicarán al enlace.
        link.className = className;

        // textContent define de forma segura el texto mostrado dentro del enlace.
        link.textContent = label;

        // return entrega el enlace construido para que createVehicleCard() pueda usarlo.
        return link;
    }

    // Declara una función que construye una tarjeta completa para un vehículo.
    // vehicle será un objeto obtenido de data.items.
    function createVehicleCard(vehicle) {
        // Crea el contenedor exterior en una columna del sistema grid de Bootstrap.
        const column = document.createElement('div');

        // className asigna las clases visuales al elemento creado.
        column.className = 'col-12 col-md-6 col-xl-4';

        // Crea la tarjeta semántica HTML que contendrá la ilustración y los datos.
        const card = document.createElement('article');

        // Aplica las clases existentes para el diseño de las tarjetas del catálogo.
        card.className = 'card vehicle-card h-100';

        // Crea el contenedor de la imagen o la ilustración alternativa.
        const illustration = document.createElement('div');

        // vehicle-illustration coincide con las clases CSS ya usadas en la plantilla Jinja.
        illustration.className = 'vehicle-illustration';

        // setAttribute() modifica un atributo HTML.
        // 'aria-hidden' evita que los lectores de pantalla anuncien la ilustración decorativa.
        // 'true' indica que el elemento está oculto para esa tecnología auxiliar.
        illustration.setAttribute('aria-hidden', 'true');

        // Comprueba si el JSON tiene una dirección image_url.
        // Un valor distinto de null o cadena vacía se considera verdadero en esta condición.
        if (vehicle.image_url) {
            // Crea el elemento HTML <img>.
            const image = document.createElement('img');

            // src indica el archivo o ruta que el navegador debe descargar.
            image.src = vehicle.image_url;

            // alt ofrece un texto alternativo para la imagen.
            // Está vacío porque la ilustración se considera decorativa.
            image.alt = '';

            // className aplica el estilo de foto de vehículo existente.
            image.className = 'vehicle-photo';

            // append() añade image dentro de illustration.
            illustration.append(image);
        } else {
            // Si no existe imagen, se crea un texto con el nombre de la marca.
            const brandLabel = document.createElement('span');

            // Asigna la clase CSS usada por la plantilla original.
            brandLabel.className = 'vehicle-illustration-label';

            // || es el operador "o" y selecciona la primera opción utilizable.
            // Si vehicle.brand está vacío, null o undefined, usa 'Sin marca'.
            brandLabel.textContent = vehicle.brand || 'Sin marca';

            // Añade la etiqueta dentro del contenedor ilustrativo.
            illustration.append(brandLabel);
        }

        // Crea el contenedor principal de los datos visibles de la tarjeta.
        const body = document.createElement('div');

        // Aplica el estilo de Bootstrap y el estilo propio del catálogo.
        body.className = 'card-body';

        // Crea una fila flexible para colocar marca, modelo e identificador.
        const heading = document.createElement('div');

        // Las clases de Bootstrap separan elementos con flexbox y un espacio entre ellos.
        heading.className = 'd-flex justify-content-between align-items-start gap-2';

        // Crea el contenedor que agrupará marca y modelo.
        const titleGroup = document.createElement('div');

        // Crea el elemento de texto para mostrar la marca.
        const brand = document.createElement('p');

        // Aplica la clase CSS usada por las tarjetas originales.
        brand.className = 'vehicle-brand';

        // Si vehicle.brand existe se usa; si no, se muestra el texto alternativo.
        brand.textContent = vehicle.brand || 'Sin marca';

        // Crea el título HTML que contendrá el modelo del vehículo.
        const model = document.createElement('h3');

        // Aplica la clase CSS usada por el modelo original.
        model.className = 'vehicle-model';

        // Usa vehicle.model o un texto alternativo si no existe el modelo.
        model.textContent = vehicle.model || 'Sin modelo';

        // Crea un elemento para mostrar el identificador del vehículo.
        const id = document.createElement('span');

        // Aplica la clase CSS usada para los identificadores.
        id.className = 'vehicle-id';

        // Un template literal permite insertar variables dentro de una cadena.
        // Se reconocen por las comillas inversas ` ` y por ${variable}.
        // Aquí `${vehicle.id}` se reemplaza por el número recibido en vehicle.id.
        id.textContent = `#${vehicle.id}`;

        // append() añade brand y model dentro de titleGroup.
        titleGroup.append(brand, model);

        // Añade el grupo de títulos y el identificador dentro de heading.
        heading.append(titleGroup, id);

        // Añade heading dentro del cuerpo de la tarjeta.
        body.append(heading);

        // Crea un elemento para mostrar precio y ubicación.
        const details = document.createElement('p');

        // Asigna la clase CSS usada para texto secundario.
        details.className = 'fleet-muted';

        // ?: es el operador ternario.
        // Su estructura es: condición ? valor_si_verdadero : valor_si_falso.
        // == significa igualdad flexible; aquí se compara con null.
        // En esta expresión vehicle.price == null detecta null o undefined.
        // === sería más estricto, pero no distinguiría ambos tipos aquí.
        const priceText = vehicle.price == null
            // Se ejecuta si no existe un precio.
            ? 'Precio no indicado'
            // Se ejecuta si existe un precio.
            : `Precio: ${formatPrice(vehicle.price)}`;

        // Obtiene la ubicación o muestra un texto alternativo.
        // || devuelve place si existe y el texto alternativo si está vacío.
        const placeText = vehicle.place || 'Ubicación no indicada';

        // Junta precio y ubicación con el símbolo ·.
        // Template literals no se usan aquí porque no hay variables entre ${}.
        details.textContent = `${priceText} · ${placeText}`;

        // Añade el párrafo de detalles al cuerpo de la tarjeta.
        body.append(details);

        // Comprueba si Flask devolvió una URL de edición o una URL de eliminación.
        // || significa que basta con que una de las dos opciones exista.
        if (vehicle.edit_url || vehicle.delete_url) {
            // Crea el contenedor de botones de acción.
            const actions = document.createElement('div');

            // Aplica la clase usada por las acciones originales.
            actions.className = 'vehicle-card-actions';

            // Comprueba específicamente si existe permiso para editar.
            if (vehicle.edit_url) {
                // append() añade el enlace devuelto por createActionLink().
                actions.append(
                    // createActionLink() crea el enlace.
                    createActionLink(
                        // url es vehicle.edit_url.
                        vehicle.edit_url,
                        // label es el texto visible del enlace.
                        'Editar',
                        // className aplica estilos de botón de Bootstrap.
                        'btn btn-primary btn-sm'
                    )
                );
            }

            // Comprueba específicamente si existe permiso para eliminar.
            if (vehicle.delete_url) {
                // Añade el enlace de eliminación al contenedor de acciones.
                actions.append(
                    createActionLink(
                        // URL recibida desde el backend.
                        vehicle.delete_url,
                        // Texto visible.
                        'Eliminar',
                        // Estilo rojo de Bootstrap para acciones peligrosas.
                        'btn btn-outline-danger btn-sm'
                    )
                );
            }

            // Añade los enlaces existentes dentro del cuerpo de la tarjeta.
            body.append(actions);
        }

        // Añade la ilustración y el cuerpo dentro de la tarjeta.
        card.append(illustration, body);

        // Añade la tarjeta completa dentro de la columna del grid.
        column.append(card);

        // Devuelve la columna terminada a renderResults().
        return column;
    }

    // Declara una función que reemplaza todas las tarjetas mostradas.
    // items es la lista de vehículos recibida de data.items.
    function renderResults(items) {
        // replaceChildren() sin argumentos elimina todos los elementos actuales.
        // Así desaparecen las tarjetas cargadas con Jinja antes de dibujar las nuevas.
        resultsContainer.replaceChildren();

        // Comprueba si la lista no contiene ningún vehículo.
        if (items.length === 0) {
            // Crea un párrafo para mostrar el resultado vacío.
            const emptyMessage = document.createElement('p');

            // Aplica la clase de texto secundario.
            emptyMessage.className = 'fleet-muted';

            // Establece el mensaje visible.
            emptyMessage.textContent = 'No hay vehículos que coincidan con los filtros.';

            // Inserta el párrafo dentro del contenedor de resultados.
            resultsContainer.append(emptyMessage);

            // return termina esta función sin continuar hacia la creación del grid.
            return;
        }

        // Crea una cuadrícula HTML para alojar las tarjetas.
        const grid = document.createElement('div');

        // row y g-3 son clases de Bootstrap que crean filas y espacios.
        grid.className = 'row g-3';

        // forEach() recorre la lista items.
        // vehicle contiene el objeto del vehículo actual en cada vuelta.
        items.forEach((vehicle) => {
            // createVehicleCard() convierte ese objeto en una columna HTML.
            // grid.append() coloca la columna dentro de la cuadrícula.
            grid.append(createVehicleCard(vehicle));
        });

        // Cuando todas las tarjetas han sido añadidas, se inserta el grid completo.
        resultsContainer.append(grid);
    }

    // Declara una función que crea los botones de paginación.
    // pagination es el objeto data.pagination recibido desde Flask.
    function renderPagination(pagination) {
        // Elimina los botones anteriores antes de crear los nuevos.
        paginationContainer.replaceChildren();

        // Si solo existe una página, no hace falta mostrar paginación.
        // <= significa "menor o igual que".
        if (pagination.pages <= 1) {
            // Termina la función sin crear ningún botón.
            return;
        }

        // Crea el botón que permitirá ir a la página anterior.
        const previous = document.createElement('button');

        // type=button evita que el botón envíe un formulario por sí mismo.
        previous.type = 'button';

        // Asigna estilos de botón con Bootstrap.
        previous.className = 'btn btn-outline-primary btn-sm';

        // Define el texto visible del botón.
        previous.textContent = 'Anterior';

        // disabled impide pulsar el botón cuando ya estamos en la primera página.
        // <= comprueba si page es 1 o menor.
        previous.disabled = pagination.page <= 1;

        // addEventListener escucha una acción del navegador.
        // 'click' significa que reaccionará al pulsar el botón.
        // () => loadResults(pagination.page - 1) es una función flecha callback.
        // Callback significa función que se entrega para que otra acción la ejecute.
        // - 1 pide la página inmediatamente anterior.
        previous.addEventListener('click', () => loadResults(pagination.page - 1));

        // Crea un texto que mostrará la posición actual.
        const pageLabel = document.createElement('span');

        // mx-2 aplica margen horizontal; estas clases pertenecen a Bootstrap.
        pageLabel.className = 'mx-2';

        // Template literals permiten insertar pagination.page y pagination.pages.
        // Las comillas inversas ` ` forman la cadena y ${...} inserta valores.
        pageLabel.textContent =
            `Página ${pagination.page} de ${pagination.pages}`;

        // Crea el botón que permitirá ir a la página siguiente.
        const next = document.createElement('button');

        // El botón no enviará el formulario al pulsarlo.
        next.type = 'button';

        // Asigna estilos visuales.
        next.className = 'btn btn-outline-primary btn-sm';

        // Define el texto visible.
        next.textContent = 'Siguiente';

        // >= significa mayor o igual que.
        // Deshabilita el botón si no existe una página posterior.
        next.disabled = pagination.page >= pagination.pages;

        // Escucha el clic y pide una página posterior.
        // + 1 suma una a la página actual.
        next.addEventListener('click', () => loadResults(pagination.page + 1));

        // append() inserta tres elementos consecutivos en el contenedor.
        paginationContainer.append(previous, pageLabel, next);
    }

    // async declara una función asíncrona.
    // Las funciones asíncronas permiten esperar tareas que tardan, como una petición HTTP.
    // page = 1 establece 1 como valor predeterminado si no se recibe otro número.
    // En Python sería parecido a def loadResults(page=1):.
    async function loadResults(page = 1) {
        // Comprueba si ya existe un controlador de petición anterior.
        if (requestController) {
            // abort() cancela la petición todavía en curso.
            // Esto evita que una búsqueda antigua responda después que una búsqueda nueva.
            requestController.abort();
        }

        // AbortController es una API incluida en los navegadores modernos.
        // Permite cancelar fetch() si ya no hace falta su respuesta.
        // new crea un nuevo controlador y lo guarda en requestController.
        requestController = new AbortController();

        // URLSearchParams crea un objeto para construir una consulta URL.
        // Ejemplo: q=Toyo&brand_id=3&page=1.
        // Es parecido a construir un diccionario que luego se convierte a texto de URL.
        const params = new URLSearchParams();

        // queryInput.value obtiene el texto escrito.
        // trim() elimina espacios en blanco al principio y al final.
        // params.set() añade q con ese texto limpio.
        params.set('q', queryInput.value.trim());

        // Añade el id seleccionado en el desplegable de marcas.
        // value vacío significa "todas las marcas".
        params.set('brand_id', brandSelect.value);

        // Añade la ubicación seleccionada.
        params.set('place', placeSelect.value);

        // Añade la página solicitada.
        // String() convierte el número a texto para la URL.
        params.set('page', String(page));

        // Solo añade precios si los filtros ya se inicializaron y existe un máximo real.
        // && significa AND: las dos condiciones deben ser verdaderas.
        // maxPrice > 0 comprueba que el precio máximo sea positivo.
        if (filtersInitialized && maxPrice > 0) {
            // min_price recibe el valor actual del deslizador mínimo.
            params.set('min_price', minPriceInput.value);

            // max_price recibe el valor actual del deslizador máximo.
            params.set('max_price', maxPriceInput.value);
        }

        // new URL() crea y valida una dirección web completa.
        // form.dataset.searchUrl obtiene data-search-url del formulario HTML.
        // En el HTML, ese atributo contiene la URL generada por Flask con url_for().
        // window.location.origin obtiene el origen actual, por ejemplo http://localhost:5000.
        const endpoint = new URL(form.dataset.searchUrl, window.location.origin);

        // endpoint.search añade los parámetros a la dirección.
        // params.toString() convierte URLSearchParams en texto compatible con una URL.
        endpoint.search = params.toString();

        // Cambia el texto visible para informar que comienza la carga.
        status.textContent = 'Cargando resultados...';

        // try inicia un bloque que intenta ejecutar operaciones que pueden fallar.
        // Si ocurre un error controlado, catch() recibirá el detalle.
        try {
            // fetch() hace una petición HTTP desde el navegador.
            // Es el equivalente JavaScript de requests.get() en Python.
            // endpoint es la URL con todos los filtros.
            // fetch recibe un segundo argumento con opciones.
            const response = await fetch(endpoint, {
                // signal conecta esta petición con requestController.
                // Así AbortController podrá cancelar fetch() con abort().
                signal: requestController.signal
            });

            // await pausa esta función hasta que fetch() termine la petición.
            // await solo puede usarse dentro de una función async.
            // response.json() interpreta el cuerpo recibido como JSON.
            // await espera a que el navegador termine de convertirlo a objeto JavaScript.
            const data = await response.json();

            // response.ok es true si el servidor respondió con un estado HTTP correcto,
            // como 200. Es false para respuestas como 400 o 404.
            if (!response.ok) {
                // throw new Error() crea un error y lo envía al bloque catch.
                // data.error es el mensaje enviado por Flask, si existe.
                // || devuelve ese mensaje o el texto alternativo si data.error no existe.
                throw new Error(data.error || 'No se pudieron cargar los resultados.');
            }

            // Comprueba si todavía no se han preparado las opciones.
            if (!filtersInitialized) {
                // initializeFilters() crea las opciones y configura los rangos de precio.
                initializeFilters(data);
            }

            // renderResults() reemplaza las tarjetas con data.items.
            renderResults(data.items);

            // renderPagination() crea los botones usando data.pagination.
            renderPagination(data.pagination);

            // Actualiza el mensaje de estado con el número total recibido.
            // Template literals insertan data.pagination.total dentro del texto.
            status.textContent = `${data.pagination.total} vehículos encontrados.`;
        } catch (error) {
            // catch recibe aquí el error producido por try.
            // error.name contiene el nombre interno del tipo de error.
            // AbortError identifica una petición cancelada con abort().
            if (error.name === 'AbortError') {
                // Una petición cancelada no debe mostrarse como un fallo real.
                // return termina loadResults() sin escribir otro mensaje.
                return;
            }

            // Para otros errores, se muestra el mensaje preparado por Error o por fetch.
            status.textContent = error.message;
        }
    }

    // Declara una función que retrasa la petición mientras se escribe.
    // Así no se hace una llamada a Flask por cada carácter pulsado.
    function scheduleSearch() {
        // clearTimeout cancela el temporizador anterior si todavía está esperando.
        // searchTimer contiene el identificador creado por setTimeout().
        window.clearTimeout(searchTimer);

        // setTimeout() espera 250 milisegundos y después ejecuta () => loadResults(1).
        // () => { ... } es una función flecha sin parámetros usada como callback.
        // Callback significa que window ejecutará esta función cuando termine la espera.
        // El segundo argumento 250 representa milisegundos.
        searchTimer = window.setTimeout(() => loadResults(1), 250);
    }

    // addEventListener() registra una reacción ante un evento del navegador.
    // 'input' ocurre cada vez que el usuario cambia el texto del campo.
    // scheduleSearch es el callback que se ejecutará al producirse ese evento.
    queryInput.addEventListener('input', scheduleSearch);

    // 'change' ocurre cuando el usuario elige una marca distinta.
    // () => loadResults(1) es una función flecha sin parámetros.
    // La función pide la primera página porque el conjunto de resultados cambió.
    brandSelect.addEventListener('change', () => loadResults(1));

    // Igual que con la marca, vuelve a la primera página al cambiar la ubicación.
    placeSelect.addEventListener('change', () => loadResults(1));

    // Escucha cambios en el deslizador de precio mínimo.
    // 'input' permite actualizar mientras el usuario arrastra el control.
    minPriceInput.addEventListener('input', () => {
        // Number() convierte los valores HTML de los deslizadores a números.
        // > significa "mayor que".
        // Si el mínimo supera al máximo, se reajusta el máximo.
        if (Number(minPriceInput.value) > Number(maxPriceInput.value)) {
            // Convierte el máximo al mismo valor que acaba de alcanzar el mínimo.
            maxPriceInput.value = minPriceInput.value;
        }

        // Actualiza los textos visibles de ambos precios.
        updatePriceLabels();

        // Espera brevemente y ejecuta una búsqueda con los nuevos límites.
        scheduleSearch();
    });

    // Escucha cambios en el deslizador de precio máximo.
    maxPriceInput.addEventListener('input', () => {
        // Si el máximo elegido queda por debajo del mínimo actual,
        // se baja también el mínimo para conservar un rango válido.
        if (Number(maxPriceInput.value) < Number(minPriceInput.value)) {
            minPriceInput.value = maxPriceInput.value;
        }

        // Actualiza los números visibles junto a ambos deslizadores.
        updatePriceLabels();

        // Programa la nueva petición después de una breve espera.
        scheduleSearch();
    });

    // Escucha el envío del formulario.
    // submit ocurre al pulsar Enter o al enviar el formulario.
    form.addEventListener('submit', (event) => {
        // event contiene información sobre el envío ocurrido.
        // preventDefault() evita la recarga tradicional de la página.
        // De esta forma fetch() puede actualizar solo las partes necesarias.
        event.preventDefault();

        // Pide expresamente la primera página de los resultados.
        loadResults(1);
    });

    // Ejecuta loadResults() una vez al cargar el script.
    // Sin argumentos, page toma su valor predeterminado: 1.
    // Esta llamada recibe las opciones, la lista inicial y los límites de precio.
    loadResults();

// Cierra la función ejecutada inmediatamente creada al comienzo.
// Los comentarios explican pero no modifican el comportamiento del bloque.
})();
