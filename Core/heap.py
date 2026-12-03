"""Montículo máximo (max-heap): la cola de prioridad de las tareas.

Es una lista de Python que usamos como si fuera un árbol:
  - la posición 0 no se usa, así la primera tarea queda en la posición 1
  - el hijo izquierdo de la posición i está en 2*i
  - el hijo derecho está en 2*i + 1
  - el padre está en i // 2

La regla del montículo: cada tarea es más urgente (o igual) que sus dos hijos.
Por eso la tarea más urgente siempre está en la posición 1.
"""


class MonticuloMax:
    def __init__(self):
        self._a = [None]  # la posición 0 se deja vacía a propósito

    def __len__(self): # Devuelve el tamanio de la lista 
        return len(self._a) - 1

    def esta_vacio(self) -> bool: # Devuelve true si la lista esta vacia 
        return len(self) == 0

    def a_lista(self): # Devuelve una copia de las tareas, sin ningún orden en particular.
        return self._a[1:]

    def maximo(self): # Devuelve la primer tarea de la lista 
        if self.esta_vacio():
            raise IndexError("No hay tareas en el montículo.")
        return self._a[1]

    # Insertamos una tarea al final de la lista y se va subiendo dependiendo si es mas importante q su padre 
    def insertar(self, tarea): 
        self._a.append(tarea)
        self._subir(len(self))

    def extraer_max(self):
        """Saca y devuelve la tarea más urgente (la de la posición 1)."""
        if self.esta_vacio():
            raise IndexError("No hay tareas en el montículo.")
        return self._quitar_en(1)

    def eliminar(self, id_tarea):
        """Saca la tarea con ese id, esté donde esté.

        Como no sabemos en qué posición está, la buscamos recorriendo la lista.
        """
        for i in range(1, len(self._a)):
            if self._a[i].id == id_tarea:
                return self._quitar_en(i)
        raise KeyError(f"No existe una tarea con id {id_tarea}.")

    def max_heapify(self, i):
        """Baja la tarea de la posición i mientras algún hijo sea más urgente.

        Mira a los dos hijos, se queda con el más urgente y, si es más urgente
        que la tarea de i, se intercambian. Luego repite desde la nueva posición.
        """
        n = len(self)
        izq, der = 2 * i, 2 * i + 1

        mayor = i
        if izq <= n and self._a[izq] > self._a[mayor]:
            mayor = izq
        if der <= n and self._a[der] > self._a[mayor]:
            mayor = der

        if mayor != i:
            self._a[i], self._a[mayor] = self._a[mayor], self._a[i]
            self.max_heapify(mayor)

    def es_valido(self):
        """Revisa que ninguna tarea sea más urgente que su padre (para las pruebas)."""
        return all(not (self._a[i // 2] < self._a[i]) for i in range(2, len(self._a)))

    # ------------------------------------------------------------------
    def _quitar_en(self, i):
        """Quita la tarea de la posición i y arregla el montículo.

        El truco: tapamos el hueco con la última tarea de la lista y borramos
        la última posición. Esa tarea pudo quedar mal ubicada, así que la
        subimos o la bajamos según haga falta.
        """
        tarea = self._a[i]
        self._a[i] = self._a[-1]
        self._a.pop()

        if i < len(self._a):  # si no quitamos justo la última
            self._subir(i)
            self.max_heapify(i)
        return tarea

    def _subir(self, i):
        """Sube la tarea de la posición i mientras sea más urgente que su padre."""
        while i > 1 and self._a[i // 2] < self._a[i]:
            self._a[i // 2], self._a[i] = self._a[i], self._a[i // 2]
            i = i // 2