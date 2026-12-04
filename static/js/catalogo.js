const formulario = document.getElementById("formBusqueda");
const resultados = document.getElementById("resultadosLibros");
formulario.elements["categoria"].addEventListener("change", () => {
    formulario.requestSubmit();
});
formulario.addEventListener("submit", async (event) => {
    event.preventDefault();

    const busqueda = formulario.elements["q"].value.trim();
    const categoria = formulario.elements["categoria"].value;

    try {
        const respuesta = await fetch(
            `/api/libros/?q=${encodeURIComponent(busqueda)}&categoria=${encodeURIComponent(categoria)}`
        );

        if (!respuesta.ok) {
            throw new Error("Error al consultar la API");
        }

        const libros = await respuesta.json();

        mostrarLibros(libros);

    } catch (error) {
        console.error(error);
        resultados.textContent = "No se ha podido realizar la búsqueda.";
    }
});

function mostrarLibros(libros) {
    resultados.replaceChildren();

    if (libros.length === 0) {
        const mensaje = document.createElement("p");
        mensaje.textContent = "No se han encontrado libros.";
        resultados.appendChild(mensaje);
        return;
    }

    libros.forEach(libro => {
        const columna = document.createElement("div");
        columna.className = "col-md-6 col-lg-4";

        const tarjeta = document.createElement("div");
        tarjeta.className = "card h-100 pt-3";

        const imagen = document.createElement("img");
        imagen.src = libro.portada || resultados.dataset.sinPortada;
        imagen.className = "card-img-top portada-catalogo";
        imagen.alt = libro.portada
            ? `Portada de ${libro.titulo}`
            : "Portada no disponible";

        const cuerpo = document.createElement("div");
        cuerpo.className = "card-body";

        const titulo = document.createElement("h2");
        titulo.className = "card-title h5";

        const enlace = document.createElement("a");
        enlace.href = `/libros/${libro.id}/`;
        enlace.className = "text-decoration-none";
        enlace.textContent = libro.titulo;

        titulo.appendChild(enlace);
        cuerpo.appendChild(titulo);

        const datos = {
            "Autores": libro.autores.join(", "),
            "Categorías": libro.categorias.join(", "),
            "Editorial": libro.editorial,
            "Año": libro.anio_publicacion
        };

        for (const [etiqueta, valor] of Object.entries(datos)) {
            const parrafo = document.createElement("p");
            parrafo.className = "card-text";

            const texto = document.createElement("strong");
            texto.textContent = `${etiqueta}: `;

            parrafo.append(texto, valor ?? "");
            cuerpo.appendChild(parrafo);
        }

        const disponibilidad = document.createElement("p");
        disponibilidad.className = "card-text";

        const etiqueta = document.createElement("strong");
        etiqueta.textContent = "Disponibilidad: ";

        const estado = document.createElement("span");
        estado.className = libro.disponibles > 0
            ? "text-success"
            : "text-danger";

        estado.textContent = libro.disponibles > 0
            ? `${libro.disponibles} ejemplar(es) disponible(s)`
            : "No disponible";

        disponibilidad.append(etiqueta, estado);
        cuerpo.appendChild(disponibilidad);

        tarjeta.append(imagen, cuerpo);
        columna.appendChild(tarjeta);
        resultados.appendChild(columna);
    });
}