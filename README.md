# Sistema de Biblioteca

Aplicación web desarrollada con Python y Flask para gestionar
libros, personas, préstamos y devoluciones.

## Estado actual

La primera versión permite registrar y consultar libros.
Los módulos de personas, préstamos y devoluciones se integrarán
en una siguiente versión.

## Tecnologías

- Python
- Flask
- Flask-SQLAlchemy
- SQLite para desarrollo local
- Git y GitHub

## Ejecutar el proyecto en Windows

1. Crear un entorno virtual:

   py -m venv .venv

2. Instalar las dependencias:

   .\.venv\Scripts\python.exe -m pip install -r requirements.txt

3. Iniciar la aplicación:

   .\.venv\Scripts\python.exe app.py

4. Abrir en el navegador:

   http://127.0.0.1:5000

## Trabajo grupal

El proyecto utiliza ramas y pull requests para revisar e integrar
los cambios de los integrantes.

## Automatización

El proyecto utiliza Jenkins para preparar la aplicación,
ejecutar pruebas y desplegarla en Render.
