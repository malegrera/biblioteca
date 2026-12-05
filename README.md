# Biblioteca de la asociación sindical

Aplicación web para gestionar la biblioteca de una asociación, desarrollada con Python y Django.

## Tecnologías utilizadas

- Python y Django
- Django REST Framework
- HTML, CSS y JavaScript
- Bootstrap y Sass
- SQLite (desarrollo)
- PostgreSQL (producción)
- Django Jazzmin (personalización del panel de administración)
- Cloudinary (almacenamiento de portadas en producción)
- Heroku (despliegue de la aplicación)

## Requisitos previos

Para instalar y ejecutar la aplicación es necesario tener instalado:

- Python
- Node.js (incluye npm)

## Instalación

1. Descargar o clonar el repositorio de GitHub.
2. Crear un entorno virtual:

   ```powershell
   python -m venv .venv
   ```

3. Activar el entorno virtual en Windows:

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

4. Instalar las dependencias de Python:

   ```powershell
   pip install -r requirements.txt
   ```
5. Instalar las dependencias de npm:

   ```powershell
   npm install
   ```
6. Compilar los estilos Sass:
   
   ```powershell
   npm run css:build
   ```

7. Aplicar las migraciones:

   ```powershell
   python manage.py migrate
   ```

8. Iniciar el servidor:

   ```powershell
   python manage.py runserver
   ```

9. Abrir en el navegador:

   http://127.0.0.1:8000/

## Funcionalidades implementadas

- Consulta del catálogo de libros.
- Búsqueda de libros y filtrado por categorías.
- Autenticación de usuarios y control de acceso.
- Consulta de préstamos por parte de los socios.
- Gestión de libros, autores, categorías, ejemplares,
  socios y préstamos.
- Control de disponibilidad de ejemplares y registro
  de devoluciones.
- API REST para la consulta de libros.

## Despliegue

La aplicación está desplegada en Heroku, utilizando PostgreSQL 
como base de datos y Cloudinary para el almacenamiento de las 
portadas de los libros.

[Acceder a la aplicación](https://biblioteca-tfm-fe69317c448f.herokuapp.com/)

## Estado del proyecto

El proyecto se encuentra en fase de desarrollo. Actualmente 
dispone de una primera versión funcional desplegada en Heroku, 
que incluye las principales funcionalidades de consulta y 
gestión de la biblioteca.

En la siguiente fase se completarán las pruebas y se incorporarán 
mejoras de funcionalidad, usabilidad y accesibilidad.