# Gestor de tareas: montículo + árbol AVL

Proyecto de Análisis y Diseño de Algoritmos 1. Sistema de gestión de tareas con interfaz web (Flask):

- **Montículo máximo** (`Core/heap.py`): cola de prioridad; la tarea más urgente siempre está a mano.
- **Árbol AVL** (`Core/avl.py`): índice por id único con búsqueda, inserción y eliminación en O(log n).
- **Tarea** (`Core/tarea.py`): id, descripción, prioridad (baja, media, alta) y fecha de vencimiento.
  Desempate: prioridad, luego fecha más cercana, luego id más bajo.

## Integrantes

- Andres Felipe Rengifo Rodriguez - 202519613
- Marilyn Grijalba Bolaños -  202515702
- Alvaro Ivan Ospina - 202518232

## Requisitos

- Python 3.10 o superior
- Flask (ver `requirements.txt`)

## Cómo ejecutarlo

```bash
# 1. Clonar el repositorio y entrar a la carpeta
git clone <URL-DEL-REPOSITORIO>
cd PROJECT-ADA

# 2. (Opcional) crear un entorno virtual
python -m venv venv
source venv/bin/activate        # En Windows: venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Iniciar la aplicación
python app.py
```

Ejecutar siempre desde la carpeta raíz `PROJECT-ADA` (no desde `Core/`).

Abrir en el navegador: <http://127.0.0.1:5000>

## Uso

| Acción | Qué hace en las estructuras |
|---|---|
| Agregar tarea | Inserta en el montículo y en el AVL |
| Completar la más urgente | `extraer_max` del montículo y eliminación en el AVL |
| Completar/eliminar una tarea | Elimina de ambas estructuras |
| Buscar por id | Búsqueda en el AVL |
| Editar | Reinserta la tarea en ambas estructuras (la prioridad puede cambiar) |
| Cargar tareas de ejemplo | Carga las tareas 101, 102 y 103 del enunciado |

La página muestra la cola ordenada por urgencia, el índice por id y el árbol AVL dibujado
con su altura y el número de rotaciones realizadas.

## Estructura

```
PROJECT-ADA/
├── app.py              # Aplicación Flask y lógica que sincroniza heap y AVL
├── Core/
│   ├── __init__.py
│   ├── heap.py         # MonticuloMax
│   ├── avl.py          # ArbolAVL
│   └── tarea.py        # Clase Tarea
├── templates/
│   ├── index.html      # Página principal
│   └── editar.html     # Edición de una tarea
├── static/estilos.css
├── requirements.txt
├── pytest.ini
└── README.md
```
