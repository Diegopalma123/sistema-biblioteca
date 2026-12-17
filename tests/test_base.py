import os
import unittest

# Usamos una base temporal para no modificar los datos de la aplicación.
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

from app import app


class PruebasBase(unittest.TestCase):
    def setUp(self):
        self.cliente = app.test_client()

    def test_pagina_inicio_disponible(self):
        respuesta = self.cliente.get("/")

        self.assertEqual(respuesta.status_code, 200)
        self.assertIn(
            "Sistema de Biblioteca",
            respuesta.get_data(as_text=True),
        )

    def test_no_registrar_libro_sin_titulo(self):
        respuesta = self.cliente.post(
            "/libros",
            data={
                "titulo": "   ",
                "autor": "Autor de prueba",
                "cantidad": "1",
            },
        )

        self.assertEqual(respuesta.status_code, 200)
        self.assertIn(
            "El título y el autor son obligatorios.",
            respuesta.get_data(as_text=True),
        )


if __name__ == "__main__":
    unittest.main()