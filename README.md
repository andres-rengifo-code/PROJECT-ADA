# Gestor de tareas con montículo y árbol AVL

Proyecto de Análisis y Desarrollo de Algoritmos (ADA). Es una aplicación web de productividad donde cada tarea se guarda en **dos estructuras de datos a la vez**:

| Estructura | Para qué sirve | Costo |
|---|---|---|
| Montículo máximo (heap) | Saber cuál es la tarea más urgente | Insertar y extraer: O(log n) |
| Árbol AVL | Buscar, insertar y eliminar tareas por su id | O(log n), siempre equilibrado |

Cada tarea tiene: **id único, descripción, prioridad (alta, media, baja) y fecha de vencimiento**. Si dos tareas tienen la misma prioridad, es más urgente la que vence antes.

## Requisitos

- Python 3.10 o superior
- pip

## Cómo ejecutar el programa

1. Clona el repositorio y entra a la carpeta:

   ```bash
   git clone https://github.com/andres-rengifo-code/PROJECT-ADA.git
   cd PROJECT-ADA
   ```

2. (Opcional, recomendado) Crea un entorno virtual:

   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Linux / macOS
   source venv/bin/activate
   ```

3. Instala las dependencias:

   ```bash
   pip install -r requirements.txt
   ```

4. Inicia la aplicación:

   ```bash
   python app.py
   ```

5. Abre en el navegador: **http://127.0.0.1:5000**

## Cómo usar la interfaz

- **Agregar tarea:** formulario de la derecha (id, descripción, prioridad y fecha). La tarea se inserta en el heap y en el AVL.
- **Lista de tareas:** aparece ordenada de la más urgente a la menos urgente.
- **Completar la más urgente:** extrae la tarea de mayor prioridad del heap y la elimina también del AVL.
- **Completar / Editar una tarea concreta:** botones en cada fila. Al editar, la tarea se reubica en el heap si cambió su prioridad o fecha.
- **Buscar por id:** consulta el AVL directamente.
- **Estado de las estructuras:** muestra el arreglo del heap, el dibujo del AVL, su altura y cuántas rotaciones ha hecho.
- **Cargar tareas de ejemplo:** botón que aparece con la lista vacía; agrega las tareas 101, 102 y 103 del enunciado.

> Los datos viven en memoria: al reiniciar la aplicación se pierden.

## Pruebas

```bash
pytest
```

Las pruebas van en la carpeta `tests/` (configurado en `pytest.ini`).

## Estructura del proyecto

```
PROJECT-ADA/
├── app.py              # Servidor Flask: rutas y conexión entre heap y AVL
├── Core/
│   ├── __init__.py
│   ├── tarea.py        # Clase Tarea y criterio de urgencia
│   ├── heap.py         # Montículo máximo (cola de prioridad)
│   └── avl.py          # Árbol AVL con rotaciones
├── templates/
│   ├── base.html       # Plantilla común
│   ├── index.html      # Página principal
│   └── editar.html     # Edición de una tarea
├── static/
│   └── style.css
├── tests/              # Pruebas con pytest
├── pytest.ini
├── requirements.txt
└── README.md
```

## Integrantes

- Marilyn Grijalba
- Andres Renjifo
- Alvaro Ivan