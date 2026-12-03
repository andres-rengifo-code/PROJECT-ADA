"""Árbol AVL: guarda las tareas ordenadas por id para encontrarlas rápido.

Un AVL es un árbol de búsqueda que se mantiene equilibrado: en cada nodo, la
altura de la rama izquierda y la de la derecha se diferencian en 1 como máximo
(una hoja tiene altura 1). Gracias a eso buscar, insertar y eliminar siempre
son rápidos (O(log n)), aunque los ids lleguen en orden.

Cuando al insertar o eliminar un nodo queda desequilibrado (X), hay 4 casos:
  caso 1: X pesa a la izquierda por su hijo izquierdo   -> rotación simple izquierda
  caso 2: X pesa a la izquierda por el hijo derecho de su hijo izquierdo
                                                        -> rotación doble derecha-izquierda
  caso 3: X pesa a la derecha por el hijo izquierdo de su hijo derecho
                                                        -> rotación doble izquierda-derecha
  caso 4: X pesa a la derecha por su hijo derecho       -> rotación simple derecha

Ojo con los nombres: son los de las diapositivas. "Rotación simple izquierda"
sube el hijo izquierdo de X (otros libros le dicen rotación a la derecha).
"""


class NodoAVL:
    def __init__(self, tarea):
        self.id = tarea.id  # por este número se ordena el árbol
        self.tarea = tarea
        self.altura = 1
        self.izquierdo = None
        self.derecho = None


class ArbolAVL:
    def __init__(self):
        self.raiz = None
        self.cantidad = 0
        self.rotaciones = 0  # cuántas rotaciones se han hecho (para mostrar y probar)

    def __len__(self):
        return self.cantidad

    def altura(self):
        return self._altura(self.raiz)

    def insertar(self, tarea):
        """Guarda la tarea en el árbol. Si el id ya existe, da error."""
        self.raiz = self._insertar(self.raiz, tarea)
        self.cantidad += 1

    def buscar(self, id_tarea):
        """Devuelve la tarea con ese id, o None si no existe."""
        nodo = self.raiz
        while nodo is not None:
            if id_tarea == nodo.id:
                return nodo.tarea
            nodo = nodo.izquierdo if id_tarea < nodo.id else nodo.derecho
        return None

    def eliminar(self, id_tarea):
        """Quita la tarea con ese id y la devuelve. Si no existe, da error."""
        tarea = self.buscar(id_tarea)
        if tarea is None:
            raise KeyError(f"No existe una tarea con id {id_tarea}.")
        self.raiz = self._eliminar(self.raiz, id_tarea)
        self.cantidad -= 1
        return tarea

    def inorden(self):
        """Devuelve todas las tareas ordenadas por id (de menor a mayor)."""
        resultado = []

        def recorrer(nodo):
            if nodo is not None:
                recorrer(nodo.izquierdo)
                resultado.append(nodo.tarea)
                recorrer(nodo.derecho)

        recorrer(self.raiz)
        return resultado

    def dibujar(self):
        """Devuelve el árbol escrito como texto, para mostrarlo en la página."""
        lineas = []

        def recorrer(nodo, nivel, etiqueta):
            if nodo is None:
                return
            lineas.append("    " * nivel + etiqueta + f"{nodo.id} (altura {nodo.altura})")
            recorrer(nodo.izquierdo, nivel + 1, "izq: ")
            recorrer(nodo.derecho, nivel + 1, "der: ")

        recorrer(self.raiz, 0, "")
        return "\n".join(lineas) if lineas else "(árbol vacío)"

    def es_valido(self):
        """Revisa que el árbol esté bien armado y equilibrado (para las pruebas)."""

        def revisar(nodo, minimo, maximo):
            # Devuelve la altura real de la rama, o None si encuentra algún error.
            if nodo is None:
                return 0
            if (minimo is not None and nodo.id <= minimo) or (maximo is not None and nodo.id >= maximo):
                return None  # los ids no están ordenados
            izq = revisar(nodo.izquierdo, minimo, nodo.id)
            der = revisar(nodo.derecho, nodo.id, maximo)
            if izq is None or der is None:
                return None
            if abs(izq - der) > 1 or nodo.altura != 1 + max(izq, der):
                return None  # desequilibrado o con la altura mal guardada
            return nodo.altura

        return revisar(self.raiz, None, None) is not None

    # ------------------------------------------------------------------
    # Insertar y eliminar (recursivos)
    # ------------------------------------------------------------------
    def _insertar(self, nodo, tarea):
        if nodo is None:
            return NodoAVL(tarea)
        if tarea.id < nodo.id:
            nodo.izquierdo = self._insertar(nodo.izquierdo, tarea)
        elif tarea.id > nodo.id:
            nodo.derecho = self._insertar(nodo.derecho, tarea)
        else:
            raise ValueError(f"Ya existe una tarea con id {tarea.id}.")
        return self._equilibrar(nodo)  # al volver, vamos arreglando hacia la raíz

    def _eliminar(self, nodo, id_tarea):
        if nodo is None:
            return None
        if id_tarea < nodo.id:
            nodo.izquierdo = self._eliminar(nodo.izquierdo, id_tarea)
        elif id_tarea > nodo.id:
            nodo.derecho = self._eliminar(nodo.derecho, id_tarea)
        else:
            # Si le falta un hijo, lo reemplaza el otro.
            if nodo.izquierdo is None:
                return nodo.derecho
            if nodo.derecho is None:
                return nodo.izquierdo
            # Si tiene los dos hijos, toma el lugar el siguiente id más grande
            # (el más a la izquierda de la rama derecha) y luego lo borramos de allá.
            sucesor = nodo.derecho
            while sucesor.izquierdo is not None:
                sucesor = sucesor.izquierdo
            nodo.id, nodo.tarea = sucesor.id, sucesor.tarea
            nodo.derecho = self._eliminar(nodo.derecho, sucesor.id)
        return self._equilibrar(nodo)

    # ------------------------------------------------------------------
    # Equilibrio y rotaciones
    # ------------------------------------------------------------------
    @staticmethod
    def _altura(nodo):
        return nodo.altura if nodo else 0

    def _actualizar_altura(self, nodo):
        nodo.altura = 1 + max(self._altura(nodo.izquierdo), self._altura(nodo.derecho))

    def _factor(self, nodo):
        """Altura de la rama izquierda menos la de la derecha."""
        return self._altura(nodo.izquierdo) - self._altura(nodo.derecho)

    def _equilibrar(self, x):
        """Actualiza la altura de x y, si quedó desequilibrado, aplica el caso que toque.

        Devuelve el nodo que queda en el lugar de x (x mismo, o el que lo reemplazó).
        """
        self._actualizar_altura(x)
        factor = self._factor(x)

        if factor > 1:  # pesa a la izquierda
            if self._factor(x.izquierdo) >= 0:
                return self._rotacion_simple_izquierda(x)  # caso 1
            return self._rotacion_doble_di(x)  # caso 2

        if factor < -1:  # pesa a la derecha
            if self._factor(x.derecho) <= 0:
                return self._rotacion_simple_derecha(x)  # caso 4
            return self._rotacion_doble_id(x)  # caso 3

        return x

    def _rotacion_simple_izquierda(self, x):
        """Sube el hijo izquierdo de x y x pasa a ser su hijo derecho."""
        hi = x.izquierdo
        x.izquierdo = hi.derecho
        hi.derecho = x
        self._actualizar_altura(x)
        self._actualizar_altura(hi)
        self.rotaciones += 1
        return hi

    def _rotacion_simple_derecha(self, x):
        """Sube el hijo derecho de x y x pasa a ser su hijo izquierdo."""
        hd = x.derecho
        x.derecho = hd.izquierdo
        hd.izquierdo = x
        self._actualizar_altura(x)
        self._actualizar_altura(hd)
        self.rotaciones += 1
        return hd

    def _rotacion_doble_di(self, x):
        """Primero rota el hijo izquierdo hacia la derecha y luego rota x (caso 2)."""
        x.izquierdo = self._rotacion_simple_derecha(x.izquierdo)
        return self._rotacion_simple_izquierda(x)

    def _rotacion_doble_id(self, x):
        """Primero rota el hijo derecho hacia la izquierda y luego rota x (caso 3)."""
        x.derecho = self._rotacion_simple_izquierda(x.derecho)
        return self._rotacion_simple_derecha(x)