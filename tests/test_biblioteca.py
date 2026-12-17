import os
import unittest
import uuid

# Esta base temporal existe únicamente mientras se ejecutan las pruebas.
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

from app import Libro, Persona, Prestamo, app, db

class PruebasBiblioteca(unittest.TestCase):
    def setUp(self):
        self.cliente = app.test_client()

        # Identificador único para no chocar con datos existentes.
        self.identificador = uuid.uuid4().hex

        with app.app_context():
            libro = Libro(
                titulo=f"Libro de prueba {self.identificador}",
                autor="Autor de prueba",
                cantidad_total=2,
                cantidad_disponible=2,
            )

            persona = Persona(
                nombre="Persona de prueba",
                identificacion=f"T{self.identificador[:20]}",
            )

            db.session.add_all([libro, persona])
            db.session.commit()

            self.libro_id = libro.id
            self.persona_id = persona.id

    def tearDown(self):
        with app.app_context():
            prestamos = db.session.execute(
                db.select(Prestamo).where(
                    Prestamo.libro_id == self.libro_id
                )
            ).scalars().all()

            for prestamo in prestamos:
                db.session.delete(prestamo)

            libro = db.session.get(Libro, self.libro_id)
            persona = db.session.get(Persona, self.persona_id)

            if libro:
                db.session.delete(libro)

            if persona:
                db.session.delete(persona)

            db.session.commit()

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

    def test_registrar_prestamo_disminuye_disponibilidad(self):
        respuesta = self.cliente.post(
            "/prestamos",
            data={
                "libro_id": self.libro_id,
                "persona_id": self.persona_id,
            },
        )

        self.assertEqual(respuesta.status_code, 302)

        with app.app_context():
            libro = db.session.get(Libro, self.libro_id)

            prestamo = db.session.execute(
                db.select(Prestamo).where(
                    Prestamo.libro_id == self.libro_id
                )
            ).scalar_one()

            self.assertEqual(libro.cantidad_disponible, 1)
            self.assertFalse(prestamo.devuelto)

    def test_devolucion_aumenta_disponibilidad_solo_una_vez(self):
        self.cliente.post(
            "/prestamos",
            data={
                "libro_id": self.libro_id,
                "persona_id": self.persona_id,
            },
        )

        with app.app_context():
            prestamo = db.session.execute(
                db.select(Prestamo).where(
                    Prestamo.libro_id == self.libro_id
                )
            ).scalar_one()

            prestamo_id = prestamo.id

        self.cliente.post(f"/devoluciones/{prestamo_id}")
        self.cliente.post(f"/devoluciones/{prestamo_id}")

        with app.app_context():
            libro = db.session.get(Libro, self.libro_id)
            prestamo = db.session.get(Prestamo, prestamo_id)

            self.assertEqual(libro.cantidad_disponible, 2)
            self.assertTrue(prestamo.devuelto)


if __name__ == "__main__":
    unittest.main()