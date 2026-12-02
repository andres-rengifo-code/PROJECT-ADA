"""Clase Tarea: representa una tarea del sistema de productividad."""

from __future__ import annotations

from datetime import date
from enum import IntEnum


class Prioridad(IntEnum):
    """Prioridad de una tarea."""
    
    ALTA = 1
    MEDIA = 2
    BAJA = 3

    @classmethod
    def desde_texto(cls, texto: str) -> "Prioridad":
        """Convierte 'alta', 'Media', 'BAJA'... en un Prioridad."""
        try:
            return cls[texto.strip().upper()]
        except (KeyError, AttributeError):
            raise ValueError(
                f"Prioridad inválida: {texto!r}. Use: alta, media o baja."
            )

    @property
    def etiqueta(self) -> str:
        """Texto para mostrar en pantalla: 'Alta', 'Media', 'Baja'."""
        return self.name.capitalize()


class Tarea:
    """Una tarea con id único, descripción, prioridad y fecha de vencimiento."""

    def __init__(
        self,
        id: int,
        descripcion: str,
        prioridad: Prioridad | str,
        fecha_vencimiento: date | str,
    ):
        if not isinstance(id, int) or id <= 0:
            raise ValueError("El id debe ser un entero positivo.")

        descripcion = (descripcion or "").strip()
        if not descripcion:
            raise ValueError("La descripción no puede estar vacía.")

        if isinstance(prioridad, str):
            prioridad = Prioridad.desde_texto(prioridad)

        if isinstance(fecha_vencimiento, str):
            try:
                fecha_vencimiento = date.fromisoformat(fecha_vencimiento)
            except ValueError:
                raise ValueError("La fecha debe tener el formato AAAA-MM-DD.")

        self.id = id
        self.descripcion = descripcion
        self.prioridad = Prioridad(prioridad)
        self.fecha_vencimiento = fecha_vencimiento

    # ------------------------------------------------------------------
    # Clave de ordenamiento (la usa el heap)
    # ------------------------------------------------------------------
    def clave(self) -> tuple:
        """Clave para ordenar: prioridad, luego fecha, luego id.

        Menor clave = tarea más urgente. El id se usa como último
        desempate para que el orden siempre sea determinista.
        """
        return (int(self.prioridad), self.fecha_vencimiento, self.id)

    def __lt__(self, otra: "Tarea") -> bool:
        return self.clave() < otra.clave()

    # ------------------------------------------------------------------
    # Igualdad: dos tareas son la misma si tienen el mismo id
    # ------------------------------------------------------------------
    def __eq__(self, otra: object) -> bool:
        return isinstance(otra, Tarea) and self.id == otra.id

    def __hash__(self) -> int:
        return hash(self.id)

    # ------------------------------------------------------------------
    # Utilidades
    # ------------------------------------------------------------------
    @property
    def vencida(self) -> bool:
        """True si la fecha de vencimiento ya pasó."""
        return self.fecha_vencimiento < date.today()

    def to_dict(self) -> dict:
        """Convierte la tarea a un diccionario listo para guardar en JSON."""
        return {
            "id": self.id,
            "descripcion": self.descripcion,
            "prioridad": self.prioridad.name.lower(),
            "fecha_vencimiento": self.fecha_vencimiento.isoformat(),
        }

    @classmethod
    def from_dict(cls, datos: dict) -> "Tarea":
        """Crea una tarea a partir de un diccionario (leído del JSON)."""
        return cls(
            id=datos["id"],
            descripcion=datos["descripcion"],
            prioridad=datos["prioridad"],
            fecha_vencimiento=datos["fecha_vencimiento"],
        )

    def __repr__(self) -> str:
        return (
            f"Tarea(id={self.id}, descripcion={self.descripcion!r}, "
            f"prioridad={self.prioridad.etiqueta}, "
            f"vence={self.fecha_vencimiento.isoformat()})"
        )


if __name__ == "__main__":
    # Prueba rápida: python -m core.tarea
    t1 = Tarea(101, "Estudiar para el examen", "alta", "2026-12-05")
    t2 = Tarea(102, "Comprar útiles escolares", "media", "2026-12-03")
    t3 = Tarea(103, "Revisar correos electrónicos", "baja", "2026-12-02")

    print(sorted([t3, t2, t1]))  # t1 primero (prioridad alta)
    print(t1.to_dict())