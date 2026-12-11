"""Aplicación web (Flask) del gestor de tareas.

Une las tres piezas del proyecto:
  - Tarea         (tarea.py): los datos de una tarea y su criterio de urgencia
  - MonticuloMax  (heap.py):  la cola de prioridad (tarea más urgente primero)
  - ArbolAVL      (avl.py):   el índice por id (búsqueda en O(log n))

Cada tarea vive en las dos estructuras a la vez, así que todas las
operaciones (agregar, eliminar, editar, completar) actualizan ambas.
"""

from datetime import date

from flask import Flask, flash, redirect, render_template, request, url_for

from Core.avl import ArbolAVL
from Core.heap import MonticuloMax
from Core.tarea import Tarea

app = Flask(__name__)
app.secret_key = "cambia-esta-clave-en-produccion"  # necesaria para flash()


class GestorTareas:
    """Mantiene sincronizados el montículo y el árbol AVL."""

    def __init__(self):
        self.heap = MonticuloMax()
        self.avl = ArbolAVL()
        self.siguiente_id = 101  # id que se asigna si el usuario no escribe uno

    def _id_automatico(self):
        while self.avl.buscar(self.siguiente_id) is not None:
            self.siguiente_id += 1
        id_nuevo = self.siguiente_id
        self.siguiente_id += 1
        return id_nuevo

    def agregar(self, id_tarea, descripcion, prioridad, fecha):
        if id_tarea is None:
            id_tarea = self._id_automatico()
        tarea = Tarea(id_tarea, descripcion, prioridad, fecha)  # valida los datos
        if self.avl.buscar(id_tarea) is not None:
            raise ValueError(f"Ya existe una tarea con id {id_tarea}.")
        self.heap.insertar(tarea)
        self.avl.insertar(tarea)
        return tarea

    def buscar(self, id_tarea):
        return self.avl.buscar(id_tarea)

    def eliminar(self, id_tarea):
        """Completar/eliminar una tarea concreta: sale del heap y del AVL."""
        self.avl.buscar(id_tarea) or self._no_existe(id_tarea)
        self.heap.eliminar(id_tarea)
        return self.avl.eliminar(id_tarea)

    def completar_mas_urgente(self):
        """Extrae la tarea de mayor prioridad del heap y la quita del AVL."""
        tarea = self.heap.extraer_max()
        self.avl.eliminar(tarea.id)
        return tarea

    def editar(self, id_tarea, descripcion, prioridad, fecha):
        """Como la prioridad puede cambiar, se saca la tarea y se vuelve a insertar."""
        if self.avl.buscar(id_tarea) is None:
            self._no_existe(id_tarea)
        nueva = Tarea(id_tarea, descripcion, prioridad, fecha)  # si falla, no se toca nada
        self.heap.eliminar(id_tarea)
        self.avl.eliminar(id_tarea)
        self.heap.insertar(nueva)
        self.avl.insertar(nueva)
        return nueva

    def cola_ordenada(self):
        """Tareas de la más urgente a la menos urgente (solo para mostrar)."""
        return sorted(self.heap.a_lista(), reverse=True)

    @staticmethod
    def _no_existe(id_tarea):
        raise KeyError(f"No existe una tarea con id {id_tarea}.")


gestor = GestorTareas()


def leer_id(texto):
    """Convierte el texto del formulario en un id entero (o None si viene vacío)."""
    texto = (texto or "").strip()
    if not texto:
        return None
    if not texto.isdigit() or int(texto) <= 0:
        raise ValueError("El id debe ser un número entero positivo.")
    return int(texto)


@app.route("/")
def index():
    encontrada = None
    buscado = request.args.get("buscar_id", "").strip()
    if buscado:
        try:
            id_buscado = leer_id(buscado)
            encontrada = gestor.buscar(id_buscado)
            if encontrada is None:
                flash(f"No se encontró ninguna tarea con id {id_buscado}.", "error")
        except ValueError as error:
            flash(str(error), "error")

    return render_template(
        "index.html",
        cola=gestor.cola_ordenada(),
        indexadas=gestor.avl.inorden(),
        arbol=gestor.avl.dibujar(),
        altura=gestor.avl.altura(),
        rotaciones=gestor.avl.rotaciones,
        total=len(gestor.avl),
        urgente=None if gestor.heap.esta_vacio() else gestor.heap.maximo(),
        encontrada=encontrada,
        buscado=buscado,
        hoy=date.today().isoformat(),
    )


@app.route("/agregar", methods=["POST"])
def agregar():
    try:
        tarea = gestor.agregar(
            leer_id(request.form.get("id")),
            request.form.get("descripcion"),
            request.form.get("prioridad"),
            request.form.get("fecha"),
        )
        flash(f"Tarea {tarea.id} agregada.", "ok")
    except ValueError as error:
        flash(str(error), "error")
    return redirect(url_for("index"))


@app.route("/completar-urgente", methods=["POST"])
def completar_urgente():
    try:
        tarea = gestor.completar_mas_urgente()
        flash(f"Completada la tarea más urgente: {tarea.id} - {tarea.descripcion}.", "ok")
    except IndexError as error:
        flash(str(error), "error")
    return redirect(url_for("index"))


@app.route("/eliminar/<int:id_tarea>", methods=["POST"])
def eliminar(id_tarea):
    try:
        gestor.eliminar(id_tarea)
        flash(f"Tarea {id_tarea} completada y eliminada.", "ok")
    except KeyError as error:
        flash(error.args[0], "error")
    return redirect(url_for("index"))


@app.route("/editar/<int:id_tarea>", methods=["GET", "POST"])
def editar(id_tarea):
    tarea = gestor.buscar(id_tarea)
    if tarea is None:
        flash(f"No existe una tarea con id {id_tarea}.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        try:
            gestor.editar(
                id_tarea,
                request.form.get("descripcion"),
                request.form.get("prioridad"),
                request.form.get("fecha"),
            )
            flash(f"Tarea {id_tarea} actualizada.", "ok")
            return redirect(url_for("index"))
        except ValueError as error:
            flash(str(error), "error")

    return render_template("editar.html", tarea=tarea)


@app.route("/ejemplo", methods=["POST"])
def ejemplo():
    """Carga las tres tareas de ejemplo del enunciado."""
    datos = [
        (101, "Estudiar para el examen", "alta"),
        (102, "Comprar útiles escolares", "media"),
        (103, "Revisar correos electrónicos", "baja"),
    ]
    agregadas = 0
    for id_tarea, descripcion, prioridad in datos:
        try:
            gestor.agregar(id_tarea, descripcion, prioridad, date.today().isoformat())
            agregadas += 1
        except ValueError:
            pass  # ya existía
    flash(f"Se cargaron {agregadas} tareas de ejemplo.", "ok")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
