# 📂 Simulador de Métodos de Asignación de Archivos

Este proyecto es una aplicación de escritorio desarrollada en Python que simula y visualiza los tres principales métodos de asignación de espacio en disco: **Asignación Contigua**, **Asignación Enlazada** y **Asignación Indexada**.

La herramienta permite a los usuarios interactuar con un disco simulado de 1980 bloques, crear y eliminar archivos, y observar en tiempo real el impacto de cada operación, incluyendo la fragmentación y el rendimiento.

## 📸 Captura de Pantalla

<img width="1498" height="926" alt="image" src="https://github.com/user-attachments/assets/50caefa2-af2e-45d5-a370-4ef4dea7b991" />


## ✨ Características Principales

* **Visualización Interactiva:** Una cuadrícula de 1980 bloques (60x33) que muestra el estado del disco (libre, ocupado, índice) en tiempo real con códigos de color.
* **Tres Métodos de Asignación:**
    * `Contigua`: Los bloques se asignan en una secuencia contigua. Permite la selección manual de bloques.
    * `Enlazada`: Los bloques se enlazan mediante punteros (visualizados con flechas al pasar el mouse).
    * `Indexada`: Un bloque de índice apunta a todos los bloques de datos (visualizado con flechas).
* **Operaciones de Archivo:**
    * **Crear:** Con tamaño específico o aleatorio para cualquiera de los tres esquemas.
    * **Leer:** Simula la lectura secuencial y aleatoria, midiendo el tiempo de acceso.
    * **Eliminar:** Libera los bloques ocupados por un archivo.
* **Métricas en Tiempo Real:** Un panel lateral que muestra:
    * Uso del disco y bloques libres.
    * **Fragmentación Externa:** (Espacios libres no contiguos).
    * **Fragmentación Interna:** (Simulada para asignación contigua).
    * Tiempos promedio de operación por esquema.
    * Conteo de archivos por esquema.
* **Compactación:** Una función para reorganizar los archivos de asignación contigua, eliminar la fragmentación externa y mostrar un reporte de los movimientos.
* **Inspección de Bloques:** Haz **doble clic** en cualquier bloque para obtener información detallada sobre él (archivo, esquema, posición, etc.).
* **Gráficos Comparativos:** Genera gráficos de `Matplotlib` para comparar el rendimiento, la distribución de archivos y el uso del espacio.
* **Pruebas Automatizadas:** Incluye botones para pruebas de estrés (1000 operaciones), mezcla de archivos y patrones de acceso.

## 🛠️ Tecnologías Utilizadas

* **Python 3:** Como lenguaje principal.
* **Tkinter:** (incluido en Python) Para la creación de la interfaz gráfica de usuario (GUI).
* **Matplotlib:** Para la generación de los gráficos de rendimiento y estadísticas.

## 🚀 Instalación y Ejecución

El proyecto es un único script de Python y no requiere una instalación compleja.

1.  Clona este repositorio:
    ```bash
    git clone [https://github.com/NunezIvan/Grupo-2---Simulador-de-Archivos.git](https://github.com/NunezIvan/Grupo-2---Simulador-de-Archivos.git)
    cd Grupo-2---Simulador-de-Archivos
    ```

2.  Asegúrate de tener las bibliotecas necesarias. `Tkinter` suele venir con Python, pero `matplotlib` quizás necesite ser instalado:
    ```bash
    pip install matplotlib
    ```

3.  Ejecuta el simulador:
    ```bash
    python simulador_Archivos.py
    ```

## 🎮 Cómo Usar

1.  **Crear un Archivo:**
    * Selecciona un **Esquema** (contigua, enlazada, indexada).
    * Define un **Tamaño** en bloques.
    * Haz clic en "Crear (Tamaño específico)" o "Crear (Tamaño aleatorio)".
    * *(Opcional para Contigua)*: Haz clic en bloques libres en la cuadrícula para seleccionarlos manualmente y luego crea el archivo.

2.  **Interactuar con el Disco:**
    * **Hover (Mouse encima):** Resalta todos los bloques de un mismo archivo (y muestra las flechas en enlazada/indexada).
    * **Doble Clic:** Muestra una ventana emergente con información detallada del bloque.

3.  **Operaciones:**
    * Usa los botones "Leer Archivo", "Eliminar Archivo" o "Compactar" para ejecutar esas acciones. Se abrirá una ventana de búsqueda si es necesario.

4.  **Analizar:**
    * Observa el panel de "Métricas en Tiempo Real" para ver estadísticas.
    * Haz clic en "Gráficos Comparativos" para abrir una nueva ventana con el análisis de `Matplotlib`.
