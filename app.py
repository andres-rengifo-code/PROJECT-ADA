"""Aplicación web (Flask) del gestor de tareas.

Cada tarea vive en DOS estructuras a la vez:
  - el montículo máximo (heap): sabe cuál es la tarea más urgente
  - el árbol AVL: encuentra cualquier tarea por su id en O(log n)
"""

from datetime import date, timedelta

from flask import Flask, flash, redirect, render_template, request, url_for

from Core.avl import ArbolAVL
from Core.heap import MonticuloMax
from Core.tarea import Tarea

app = Flask(__name__)
app.secret_key = "proyecto-ada-clave-local"  # solo sirve para mostrar los mensajes

arbol = ArbolAVL()
heap = MonticuloMax()


def leer_id(texto):
    """Convierte el texto del formulario en un id válido (entero positivo)."""
    try:
        valor = int(texto)
    except (TypeError, ValueError):
        raise ValueError("El id debe ser un número entero.")
    if valor <= 0:
        raise ValueError("El id debe ser un número entero positivo.")
    return valor


def guardar(tarea):
    """Agrega la tarea a las dos estructuras.

    Se inserta primero en el AVL: si el id ya existe, falla ahí y el heap
    no se toca, así las dos estructuras siempre tienen las mismas tareas.
    """
    arbol.insertar(tarea)
    heap.insertar(tarea)


def quitar(id_tarea):
    """Quita la tarea de las dos estructuras y la devuelve."""
    heap.eliminar(id_tarea)
    return arbol.eliminar(id_tarea)


# ----------------------------------------------------------------------
# Páginas
# ----------------------------------------------------------------------
@app.get("/")
def index():
    tareas = sorted(heap.a_lista(), reverse=True)  # de la más urgente a la menos

    consulta = request.args.get("q", "").strip()
    encontrada, error_busqueda = None, None
    if consulta:
        try:
            encontrada = arbol.buscar(leer_id(consulta))
            if encontrada is None:
                error_busqueda = f"No existe una tarea con id {consulta}."
        except ValueError as error:
            error_busqueda = str(error)

    return render_template(
        "index.html",
        tareas=tareas,
        hoy=date.today(),
        consulta=consulta,
        encontrada=encontrada,
        error_busqueda=error_busqueda,
        arbol_texto=arbol.dibujar(),
        heap_ids=[t.id for t in heap.a_lista()],
        total=len(arbol),
        altura=arbol.altura(),
        rotaciones=arbol.rotaciones,
    )


@app.route("/editar/<int:id_tarea>", methods=["GET", "POST"])
def editar(id_tarea):
    tarea = arbol.buscar(id_tarea)  # búsqueda en el AVL
    if tarea is None:
        flash(f"No existe una tarea con id {id_tarea}.", "error")
        return redirect(url_for("index"))

    valores = {
        "descripcion": tarea.descripcion,
        "prioridad": tarea.prioridad,
        "fecha": tarea.fecha_vencimiento.isoformat(),
    }

    if request.method == "POST":
        valores = {
            "descripcion": request.form.get("descripcion", ""),
            "prioridad": request.form.get("prioridad", ""),
            "fecha": request.form.get("fecha", ""),
        }
        try:
            # Se crea primero la tarea nueva: si algún dato es inválido falla
            # aquí y no se toca nada de las estructuras.
            nueva = Tarea(id_tarea, valores["descripcion"], valores["prioridad"], valores["fecha"])
        except ValueError as error:
            flash(str(error), "error")
        else:
            # La prioridad pudo cambiar, así que se saca la tarea vieja y se
            # mete la nueva para que el heap la ubique en su lugar correcto.
            quitar(id_tarea)
            guardar(nueva)
            flash(f"Tarea {id_tarea} actualizada.", "ok")
            return redirect(url_for("index"))

    return render_template("editar.html", id_tarea=id_tarea, valores=valores)


# ----------------------------------------------------------------------
# Acciones (formularios POST)
# ----------------------------------------------------------------------
@app.post("/agregar")
def agregar():
    try:
        id_tarea = leer_id(request.form.get("id"))
        tarea = Tarea(
            id_tarea,
            request.form.get("descripcion"),
            request.form.get("prioridad"),
            request.form.get("fecha"),
        )
        guardar(tarea)
        flash(f"Tarea {id_tarea} agregada.", "ok")
    except ValueError as error:
        flash(str(error), "error")
    return redirect(url_for("index"))


@app.post("/completar/<int:id_tarea>")
def completar(id_tarea):
    if arbol.buscar(id_tarea) is None:
        flash(f"No existe una tarea con id {id_tarea}.", "error")
    else:
        quitar(id_tarea)
        flash(f"Tarea {id_tarea} completada.", "ok")
    return redirect(url_for("index"))


@app.post("/completar-urgente")
def completar_urgente():
    if heap.esta_vacio():
        flash("No hay tareas pendientes.", "error")
    else:
        tarea = heap.extraer_max()  # sale del heap...
        arbol.eliminar(tarea.id)  # ...y también del AVL
        flash(f"Tarea {tarea.id} completada: {tarea.descripcion}", "ok")
    return redirect(url_for("index"))


@app.post("/ejemplo")
def cargar_ejemplo():
    """Carga las tres tareas del enunciado para probar rápido."""
    hoy = date.today()
    ejemplos = [
        (101, "Estudiar para el examen", "alta", hoy + timedelta(days=2)),
        (102, "Comprar útiles escolares", "media", hoy + timedelta(days=5)),
        (103, "Revisar correos electrónicos", "baja", hoy + timedelta(days=7)),
    ]
    for id_tarea, descripcion, prioridad, fecha in ejemplos:
        if arbol.buscar(id_tarea) is None:
            guardar(Tarea(id_tarea, descripcion, prioridad, fecha.isoformat()))
    flash("Se cargaron las tareas de ejemplo.", "ok")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)