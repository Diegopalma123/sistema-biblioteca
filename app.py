import os
from datetime import datetime
from flask import Flask, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy


app = Flask(__name__)

# Por ahora guardaremos los datos en una base local.
# Más adelante configuraremos PostgreSQL en la nube.
database_url = os.environ.get("DATABASE_URL", "sqlite:///biblioteca.db")

# Indica a SQLAlchemy que use psycopg cuando la base sea PostgreSQL.
if database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql+psycopg://", 1)
elif database_url.startswith("postgresql://"):
    database_url = database_url.replace(
        "postgresql://",
        "postgresql+psycopg://",
        1,
    )

app.config["SQLALCHEMY_DATABASE_URI"] = database_url
db = SQLAlchemy(app)


class Libro(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    autor = db.Column(db.String(150), nullable=False)
    cantidad_total = db.Column(db.Integer, nullable=False)
    cantidad_disponible = db.Column(db.Integer, nullable=False)

class Persona(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(150), nullable=False)
    identificacion = db.Column(db.String(30), nullable=False, unique=True)

class Prestamo(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    libro_id = db.Column(
        db.Integer,
        db.ForeignKey("libro.id"),
        nullable=False,
    )

    persona_id = db.Column(
        db.Integer,
        db.ForeignKey("persona.id"),
        nullable=False,
    )

    fecha_prestamo = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.now,
    )

    devuelto = db.Column(db.Boolean, nullable=False, default=False)

    libro = db.relationship("Libro")
    persona = db.relationship("Persona")


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/libros", methods=["GET", "POST"])
def libros():
    error = None

    if request.method == "POST":
        titulo = request.form.get("titulo", "").strip()
        autor = request.form.get("autor", "").strip()
        cantidad = request.form.get("cantidad", type=int)

        if not titulo or not autor:
            error = "El título y el autor son obligatorios."
        elif len(titulo) > 200 or len(autor) > 150:
            error = "El título o el autor exceden la longitud permitida."
        elif cantidad is None or cantidad < 1:
            error = "La cantidad debe ser un número entero mayor que cero."
        else:
            nuevo_libro = Libro(
                titulo=titulo,
                autor=autor,
                cantidad_total=cantidad,
                cantidad_disponible=cantidad,
            )

            db.session.add(nuevo_libro)
            db.session.commit()

            return redirect(url_for("libros"))

    lista_libros = db.session.execute(
        db.select(Libro).order_by(Libro.id.desc())
    ).scalars().all()

    return render_template(
        "libros.html",
        libros=lista_libros,
        error=error,
    )

@app.route("/personas", methods=["GET", "POST"])
def personas():
    error = None

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        identificacion = request.form.get("identificacion", "").strip()

        if not nombre or not identificacion:
            error = "El nombre y la identificación son obligatorios."
        elif len(nombre) > 150 or len(identificacion) > 30:
            error = "El nombre o la identificación son demasiado largos."
        else:
            persona_existente = db.session.execute(
                db.select(Persona).where(
                    Persona.identificacion == identificacion
                )
            ).scalar_one_or_none()

            if persona_existente:
                error = "Ya existe una persona con esa identificación."
            else:
                nueva_persona = Persona(
                    nombre=nombre,
                    identificacion=identificacion,
                )

                db.session.add(nueva_persona)
                db.session.commit()

                return redirect(url_for("personas"))

    lista_personas = db.session.execute(
        db.select(Persona).order_by(Persona.id.desc())
    ).scalars().all()

    return render_template(
        "personas.html",
        personas=lista_personas,
        error=error,
    )
@app.route("/prestamos", methods=["GET", "POST"])
def prestamos():
    error = None

    if request.method == "POST":
        libro_id = request.form.get("libro_id", type=int)
        persona_id = request.form.get("persona_id", type=int)

        libro = db.session.get(Libro, libro_id) if libro_id else None
        persona = db.session.get(Persona, persona_id) if persona_id else None

        if libro is None or persona is None:
            error = "Selecciona un libro y una persona válidos."
        elif libro.cantidad_disponible < 1:
            error = "Este libro no tiene ejemplares disponibles."
        else:
            nuevo_prestamo = Prestamo(
                libro_id=libro.id,
                persona_id=persona.id,
            )

            libro.cantidad_disponible -= 1

            db.session.add(nuevo_prestamo)
            db.session.commit()

            return redirect(url_for("prestamos"))

    lista_libros = db.session.execute(
        db.select(Libro).order_by(Libro.titulo)
    ).scalars().all()

    lista_personas = db.session.execute(
        db.select(Persona).order_by(Persona.nombre)
    ).scalars().all()

    prestamos_activos = db.session.execute(
        db.select(Prestamo)
        .where(Prestamo.devuelto.is_(False))
        .order_by(Prestamo.id.desc())
    ).scalars().all()

    return render_template(
        "prestamos.html",
        libros=lista_libros,
        personas=lista_personas,
        prestamos=prestamos_activos,
        error=error,
    )

@app.route("/devoluciones")
def devoluciones():
    prestamos_activos = db.session.execute(
        db.select(Prestamo)
        .where(Prestamo.devuelto.is_(False))
        .order_by(Prestamo.id.desc())
    ).scalars().all()

    return render_template(
        "devoluciones.html",
        prestamos=prestamos_activos,
    )


@app.route("/devoluciones/<int:prestamo_id>", methods=["POST"])
def registrar_devolucion(prestamo_id):
    prestamo = db.session.get(Prestamo, prestamo_id)

    if prestamo is None or prestamo.devuelto:
        return redirect(url_for("devoluciones"))

    prestamo.devuelto = True
    prestamo.libro.cantidad_disponible += 1

    db.session.commit()

    return redirect(url_for("devoluciones"))

with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run()