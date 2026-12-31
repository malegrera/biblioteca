const formulario = document.getElementById("formBusqueda");
const resultados = document.getElementById("resultadosLibros");
const plantilla = document.getElementById("plantillaLibro");
const numeroResultados = document.getElementById("numeroResultados");

formulario.elements["categoria"].addEventListener("change", () => {
    formulario.requestSubmit();
});
formulario.elements["disponible"].addEventListener("change", () => {
    formulario.requestSubmit();
});
formulario.elements["orden"].addEventListener("change", () => {
    formulario.requestSubmit();
});

formulario.addEventListener("submit", async (event) => {
    event.preventDefault();

    const parametros = new URLSearchParams(new FormData(formulario));

    try {
       const respuesta = await fetch(`/api/libros/?${parametros}`);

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
    numeroResultados.textContent =
    `${libros.length} resultado${libros.length === 1 ? "" : "s"}`;

    if (libros.length === 0) {
        const mensaje = document.createElement("p");
        mensaje.textContent = "No se han encontrado libros.";
        resultados.appendChild(mensaje);
        return;
    }

    libros.forEach(libro => {
        const tarjeta = plantilla.content.cloneNode(true);

        const imagen = tarjeta.querySelector(".portada-catalogo");
        if (libro.portada) {
            imagen.src = libro.portada;
            imagen.alt = `Portada de ${libro.titulo}`;
        }

        const titulo = tarjeta.querySelector(".titulo");
        titulo.href = `/libros/${libro.id}/`;
        titulo.textContent = libro.titulo;

        tarjeta.querySelector(".autores").textContent =
            libro.autores.join(", ") || "Sin autores registrados";

        tarjeta.querySelector(".categorias").textContent =
            libro.categorias.join(", ") || "Sin categorías registradas";

        tarjeta.querySelector(".editorial").textContent =
            libro.editorial ?? "";

        tarjeta.querySelector(".anio").textContent =
            libro.anio_publicacion ?? "";

        const disponibilidad = tarjeta.querySelector(".disponibilidad");
const icono = tarjeta.querySelector(".icono-disponibilidad");
const cantidad = libro.disponibles;
const disponible = cantidad > 0;

icono.classList.toggle("bi-check-circle", disponible);
icono.classList.toggle("bi-x-circle", !disponible);

for (const elemento of [icono, disponibilidad]) {
    elemento.classList.toggle("text-success", disponible);
    elemento.classList.toggle("text-danger", !disponible);
}

if (!disponible) {
    disponibilidad.textContent = "No disponible";
} else if (cantidad === 1) {
    disponibilidad.textContent = "1 ejemplar disponible";
} else {
    disponibilidad.textContent = `${cantidad} ejemplares disponibles`;
}

        resultados.appendChild(tarjeta);
    });
}
