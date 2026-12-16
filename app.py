import os

from flask import Flask, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
    "DATABASE_URL",
    "sqlite:///biblioteca.db",
)

db = SQLAlchemy(app)


class Libro(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    autor = db.Column(db.String(150), nullable=False)
    cantidad_total = db.Column(db.Integer, nullable=False)
    cantidad_disponible = db.Column(db.Integer, nullable=False)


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


with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run()