"""La clase Tarea: guarda los datos de una tarea y sabe qué tan urgente es."""

from datetime import date

# Cada prioridad tiene un número. Mientras más alto, más urgente.
VALOR_PRIORIDAD = {"baja": 1, "media": 2, "alta": 3}


class Tarea:
    def __init__(self, id, descripcion, prioridad, fecha_vencimiento):
        # Antes de guardar nada revisamos que los datos tengan sentido.
        descripcion = (descripcion or "").strip()
        if not descripcion:
            raise ValueError("La descripción no puede estar vacía.")

        prioridad = (prioridad or "").strip().lower()
        if prioridad not in VALOR_PRIORIDAD:
            raise ValueError("La prioridad debe ser alta, media o baja.")

        try:
            fecha = date.fromisoformat(fecha_vencimiento)  # formato AAAA-MM-DD
        except (TypeError, ValueError):
            raise ValueError("La fecha debe tener el formato AAAA-MM-DD.")

        self.id = id
        self.descripcion = descripcion
        self.prioridad = prioridad  # "alta", "media" o "baja"
        self.fecha_vencimiento = fecha

    def clave(self):
        """Con esto se decide cuál tarea es más urgente.

        Primero cuenta la prioridad. Si dos tareas empatan, gana la que vence
        antes, y si vuelven a empatar, gana la de id más bajo. La fecha y el id
        van en negativo para que "más cercana" y "más bajo" valgan más.
        """
        return (VALOR_PRIORIDAD[self.prioridad], -self.fecha_vencimiento.toordinal(), -self.id)

    # Estos dos métodos permiten comparar tareas con < y >.
    # Una tarea es "mayor" mientras más urgente sea.
    def __lt__(self, otra):
        return self.clave() < otra.clave()

    def __gt__(self, otra):
        return self.clave() > otra.clave()