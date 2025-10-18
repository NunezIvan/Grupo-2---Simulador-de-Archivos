import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import random
import time
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from collections import defaultdict

class Archivo:
    def __init__(self, nombre, tamaño, esquema):
        self.nombre = nombre
        self.tamaño = tamaño
        self.esquema = esquema
        self.bloques = []
        self.bloque_indice = None
        self.tiempo_creacion = time.time()

class SistemaArchivos:
    def __init__(self, total_bloques=1980):
        self.total_bloques = total_bloques
        self.bloques = ['libre'] * total_bloques
        self.archivos = {}
        self.metricas = {
            'contigua': {'accesos': [], 'tiempos': []},
            'enlazada': {'accesos': [], 'tiempos': []},
            'indexada': {'accesos': [], 'tiempos': []}
        }
        self.historial_fragmentacion = []
        self.tiempo_inicio = time.time()
        
    def bloques_libres(self):
        return self.bloques.count('libre')
    
    def calcular_fragmentacion_externa(self):
        """Calcula espacios libres no contiguos"""
        if self.bloques_libres() == 0:
            return 0
        
        fragmentos = 0
        en_fragmento = False
        
        for bloque in self.bloques:
            if bloque == 'libre':
                if not en_fragmento:
                    fragmentos += 1
                    en_fragmento = True
            else:
                en_fragmento = False
        
        return max(0, fragmentos - 1)
    
    def calcular_fragmentacion_interna(self):
        """Simula fragmentación interna (bloques parcialmente usados)"""
        total = 0
        for archivo in self.archivos.values():
            if archivo.esquema == 'contigua':
                total += 0.15
        return total
    
    def encontrar_espacio_contiguo(self, tamaño):
        """Encuentra espacio contiguo para asignación contigua"""
        count = 0
        inicio = -1
        
        for i, bloque in enumerate(self.bloques):
            if bloque == 'libre':
                if count == 0:
                    inicio = i
                count += 1
                if count == tamaño:
                    return inicio
            else:
                count = 0
                inicio = -1
        return -1
    
    def crear_archivo_contiguo(self, nombre, tamaño, bloques_seleccionados=None):
        """Asignación contigua"""
        inicio_tiempo = time.time()
        
        if bloques_seleccionados:
            bloques_seleccionados.sort()
            if len(bloques_seleccionados) != tamaño:
                return False, f"Debe seleccionar exactamente {tamaño} bloques"
            
            for i in range(len(bloques_seleccionados) - 1):
                if bloques_seleccionados[i+1] - bloques_seleccionados[i] != 1:
                    return False, "Los bloques deben ser contiguos"
            
            for bloque in bloques_seleccionados:
                if self.bloques[bloque] != 'libre':
                    return False, "Todos los bloques deben estar libres"
            
            archivo = Archivo(nombre, tamaño, 'contigua')
            archivo.bloques = bloques_seleccionados
        else:
            inicio = self.encontrar_espacio_contiguo(tamaño)
            if inicio == -1:
                return False, "No hay espacio contiguo suficiente"
            
            archivo = Archivo(nombre, tamaño, 'contigua')
            archivo.bloques = list(range(inicio, inicio + tamaño))
        
        for bloque in archivo.bloques:
            self.bloques[bloque] = f'contiguo_{nombre}'
        
        self.archivos[nombre] = archivo
        self.metricas['contigua']['tiempos'].append(time.time() - inicio_tiempo)
        
        return True, f"Archivo creado en bloques {archivo.bloques[0]}-{archivo.bloques[-1]}"
    
    def crear_archivo_enlazado(self, nombre, tamaño):
        """Asignación enlazada"""
        inicio_tiempo = time.time()
        
        bloques_libres = [i for i, b in enumerate(self.bloques) if b == 'libre']
        if len(bloques_libres) < tamaño:
            return False, "No hay suficientes bloques libres"
        
        archivo = Archivo(nombre, tamaño, 'enlazada')
        archivo.bloques = random.sample(bloques_libres, tamaño)
        
        for bloque in archivo.bloques:
            self.bloques[bloque] = f'enlazado_{nombre}'
        
        self.archivos[nombre] = archivo
        self.metricas['enlazada']['tiempos'].append(time.time() - inicio_tiempo)
        
        return True, f"Archivo creado con {tamaño} bloques enlazados"
    
    def crear_archivo_indexado(self, nombre, tamaño):
        """Asignación indexada"""
        inicio_tiempo = time.time()
        
        bloques_libres = [i for i, b in enumerate(self.bloques) if b == 'libre']
        if len(bloques_libres) < tamaño + 1:
            return False, "No hay suficientes bloques libres"
        
        archivo = Archivo(nombre, tamaño, 'indexada')
        
        archivo.bloque_indice = random.choice(bloques_libres)
        bloques_libres.remove(archivo.bloque_indice)
        self.bloques[archivo.bloque_indice] = f'indice_{nombre}'
        
        archivo.bloques = random.sample(bloques_libres, tamaño)
        
        for bloque in archivo.bloques:
            self.bloques[bloque] = f'indexado_{nombre}'
        
        self.archivos[nombre] = archivo
        self.metricas['indexada']['tiempos'].append(time.time() - inicio_tiempo)
        
        return True, f"Archivo creado con índice en bloque {archivo.bloque_indice}"
    
    def leer_archivo(self, nombre, modo='secuencial'):
        """Simula lectura de archivo"""
        if nombre not in self.archivos:
            return False, "Archivo no existe"
        
        archivo = self.archivos[nombre]
        inicio_tiempo = time.time()
        
        if modo == 'secuencial':
            tiempo_acceso = len(archivo.bloques) * 0.001
        else:
            if archivo.esquema == 'contigua':
                tiempo_acceso = 0.001
            elif archivo.esquema == 'indexada':
                tiempo_acceso = 0.002
            else:
                tiempo_acceso = len(archivo.bloques) * 0.001
        
        time.sleep(tiempo_acceso)
        tiempo_total = time.time() - inicio_tiempo
        
        self.metricas[archivo.esquema]['accesos'].append(modo)
        self.metricas[archivo.esquema]['tiempos'].append(tiempo_total)
        
        return True, f"Lectura {modo} completada en {tiempo_total*1000:.2f}ms"
    
    def eliminar_archivo(self, nombre):
        """Elimina un archivo"""
        if nombre not in self.archivos:
            return False, "Archivo no existe"
        
        archivo = self.archivos[nombre]
        
        for bloque in archivo.bloques:
            self.bloques[bloque] = 'libre'
        
        if archivo.esquema == 'indexada' and archivo.bloque_indice is not None:
            self.bloques[archivo.bloque_indice] = 'libre'
        
        del self.archivos[nombre]
        return True, f"Archivo {nombre} eliminado"
    
    def compactar(self):
        """Compactación para asignación contigua con animación"""
        inicio_tiempo = time.time()
        
        nuevos_bloques = ['libre'] * self.total_bloques
        pos = 0
        archivos_movidos = 0
        movimientos = []
        
        for archivo in self.archivos.values():
            if archivo.esquema == 'contigua':
                bloques_viejos = archivo.bloques.copy()
                nuevos_bloques_archivo = list(range(pos, pos + len(archivo.bloques)))
                
                movimientos.append({
                    'nombre': archivo.nombre,
                    'origen': bloques_viejos,
                    'destino': nuevos_bloques_archivo
                })
                
                for bloque in nuevos_bloques_archivo:
                    nuevos_bloques[bloque] = f'contiguo_{archivo.nombre}'
                
                archivo.bloques = nuevos_bloques_archivo
                pos += len(archivo.bloques)
                archivos_movidos += 1
            else:
                for bloque in archivo.bloques:
                    nuevos_bloques[bloque] = self.bloques[bloque]
                if archivo.esquema == 'indexada' and archivo.bloque_indice is not None:
                    nuevos_bloques[archivo.bloque_indice] = self.bloques[archivo.bloque_indice]
        
        self.bloques = nuevos_bloques
        tiempo_total = time.time() - inicio_tiempo
        
        return True, f"Compactación completada en {tiempo_total*1000:.2f}ms. {archivos_movidos} archivos movidos", movimientos
    
    def limpiar(self):
        """Limpia todo el disco"""
        self.bloques = ['libre'] * self.total_bloques
        self.archivos = {}
        return True, "Disco limpiado"
    
    def obtener_info_bloque(self, num_bloque):
        """Obtiene información detallada de un bloque"""
        if num_bloque < 0 or num_bloque >= self.total_bloques:
            return None
        
        estado = self.bloques[num_bloque]
        
        if estado == 'libre':
            return {
                'numero': num_bloque,
                'estado': 'Libre',
                'archivo': None,
                'tipo': 'Disponible'
            }
        
        partes = estado.split('_', 1)
        tipo = partes[0]
        nombre_archivo = partes[1] if len(partes) > 1 else 'desconocido'
        
        info = {
            'numero': num_bloque,
            'estado': tipo.capitalize(),
            'archivo': nombre_archivo
        }
        
        if nombre_archivo in self.archivos:
            archivo = self.archivos[nombre_archivo]
            info['tamaño_archivo'] = archivo.tamaño
            info['esquema'] = archivo.esquema
            info['bloques_totales'] = len(archivo.bloques)
            info['todos_bloques'] = archivo.bloques
            
            if tipo == 'indice':
                info['tipo'] = 'Bloque Índice'
                info['bloques_apuntados'] = archivo.bloques
            elif tipo == 'contiguo':
                info['tipo'] = 'Bloque de Datos (Contiguo)'
                info['posicion'] = archivo.bloques.index(num_bloque) + 1
            elif tipo == 'enlazado':
                info['tipo'] = 'Bloque de Datos (Enlazado)'
                info['posicion'] = archivo.bloques.index(num_bloque) + 1
            elif tipo == 'indexado':
                info['tipo'] = 'Bloque de Datos (Indexado)'
                info['bloque_indice'] = archivo.bloque_indice
                info['posicion'] = archivo.bloques.index(num_bloque) + 1
        
        return info

class VentanaBusquedaArchivo(tk.Toplevel):
    def __init__(self, parent, archivos, titulo, callback):
        super().__init__(parent)
        self.title(titulo)
        self.geometry("400x300")
        self.resizable(False, False)
        self.archivos = archivos
        self.callback = callback
        self.resultado = None
        
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="Buscar archivo:", font=('Arial', 10, 'bold')).pack(anchor=tk.W, pady=(0,5))
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.filtrar_archivos)
        search_entry = ttk.Entry(main_frame, textvariable=self.search_var, font=('Arial', 10))
        search_entry.pack(fill=tk.X, pady=(0,10))
        search_entry.focus()
        
        list_frame = ttk.Frame(main_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set, font=('Courier', 9))
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.listbox.yview)
        
        self.filtrar_archivos()
        
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(10,0))
        
        ttk.Button(btn_frame, text="Seleccionar", command=self.seleccionar).pack(side=tk.LEFT, padx=(0,5))
        ttk.Button(btn_frame, text="Cancelar", command=self.destroy).pack(side=tk.LEFT)
        
        self.listbox.bind('<Double-Button-1>', lambda e: self.seleccionar())
        self.bind('<Return>', lambda e: self.seleccionar())
        
        self.transient(parent)
        self.grab_set()
        
    def filtrar_archivos(self, *args):
        busqueda = self.search_var.get().lower()
        self.listbox.delete(0, tk.END)
        
        for archivo in self.archivos:
            if busqueda in archivo.lower():
                self.listbox.insert(tk.END, archivo)
    
    def seleccionar(self):
        selection = self.listbox.curselection()
        if selection:
            self.resultado = self.listbox.get(selection[0])
            self.callback(self.resultado)
            self.destroy()

class InterfazGrafica:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulador de Sistemas de Archivos - 1980 Bloques")
        self.root.geometry("1500x900")
        
        self.sistema = SistemaArchivos()
        self.contador_archivos = 0
        
        self.colores = {
            'libre': '#90EE90',
            'contiguo': '#00E2F7',
            'enlazado': '#FF8C00',
            'indexado': '#C8A2E0',
            'indice': '#DC143C',
            'seleccionado': '#E7F700',
            'seleccion_manual': '#FFD700'
        }
        
        self.bloques_seleccionados = []
        self.bloque_hover = None
        self.tooltip = None
        
        self.crear_interfaz()
        self.actualizar_visualizacion()
        
    def crear_interfaz(self):
        main_frame = ttk.Frame(self.root, padding="5")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        control_frame = ttk.LabelFrame(main_frame, text="Controles", padding="10")
        control_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)
        
        ttk.Label(control_frame, text="Crear Archivo:", font=('Arial', 10, 'bold')).grid(row=0, column=0, columnspan=2, pady=5)
        
        ttk.Label(control_frame, text="Esquema:").grid(row=1, column=0, sticky=tk.W)
        self.esquema_var = tk.StringVar(value='contigua')
        esquemas = ttk.Combobox(control_frame, textvariable=self.esquema_var, 
                                values=['contigua', 'enlazada', 'indexada'], width=15)
        esquemas.grid(row=1, column=1, pady=2)
        
        ttk.Label(control_frame, text="Tamaño (bloques):").grid(row=2, column=0, sticky=tk.W)
        self.tamaño_var = tk.StringVar(value='10')
        ttk.Entry(control_frame, textvariable=self.tamaño_var, width=17).grid(row=2, column=1, pady=2)
        
        ttk.Button(control_frame, text="Crear (Tamaño específico)", 
                  command=self.crear_archivo).grid(row=3, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E))
        
        ttk.Button(control_frame, text="Crear (Tamaño aleatorio)", 
                  command=self.crear_archivo_aleatorio).grid(row=4, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E))
        
        ttk.Button(control_frame, text="Limpiar Selección", 
                  command=self.limpiar_seleccion).grid(row=5, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E))
        
        ttk.Label(control_frame, text="Operaciones:", font=('Arial', 10, 'bold')).grid(row=6, column=0, columnspan=2, pady=(10,5))
        
        ttk.Button(control_frame, text="Leer Archivo (Secuencial)", 
                  command=lambda: self.leer_archivo('secuencial')).grid(row=7, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E))
        
        ttk.Button(control_frame, text="Leer Archivo (Aleatorio)", 
                  command=lambda: self.leer_archivo('aleatorio')).grid(row=8, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E))
        
        ttk.Button(control_frame, text="Eliminar Archivo", 
                  command=self.eliminar_archivo).grid(row=9, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E))
        
        ttk.Button(control_frame, text="Compactar (Solo contigua)", 
                  command=self.compactar).grid(row=10, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E))
        
        ttk.Button(control_frame, text="Limpiar Disco", 
                  command=self.limpiar_disco).grid(row=11, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E))
        
        ttk.Label(control_frame, text="Pruebas Automatizadas:", font=('Arial', 10, 'bold')).grid(row=12, column=0, columnspan=2, pady=(10,5))
        
        ttk.Button(control_frame, text="Prueba 1: Mezcla de archivos", 
                  command=self.prueba_mezcla).grid(row=13, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E))
        
        ttk.Button(control_frame, text="Prueba 2: Patrones acceso", 
                  command=self.prueba_patrones).grid(row=14, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E))
        
        ttk.Button(control_frame, text="Prueba 3: Estrés (1000 ops)", 
                  command=self.prueba_estres).grid(row=15, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E))
        
        ttk.Button(control_frame, text="Gráficos Comparativos", 
                  command=self.mostrar_graficos).grid(row=16, column=0, columnspan=2, pady=2, sticky=(tk.W, tk.E))
        
        viz_frame = ttk.LabelFrame(main_frame, text="Visualización del Disco (1980 bloques: 60x33) - Clic: seleccionar | Doble clic: info | Hover: resaltar", padding="10")
        viz_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)
        
        self.canvas = tk.Canvas(viz_frame, width=900, height=495, bg='white')
        self.canvas.pack()
        
        self.canvas.bind('<Motion>', self.hover_bloque)
        self.canvas.bind('<Leave>', self.leave_canvas)
        self.canvas.bind('<Button-1>', self.click_bloque)
        self.canvas.bind('<Double-Button-1>', self.doble_click_bloque)
        
        leyenda_frame = ttk.Frame(viz_frame)
        leyenda_frame.pack(pady=5)
        
        leyendas = [
            ('Libre', 'libre'),
            ('Contiguo', 'contiguo'),
            ('Enlazado', 'enlazado'),
            ('Indexado', 'indexado'),
            ('Índice', 'indice')
        ]
        
        for i, (texto, tipo) in enumerate(leyendas):
            frame = ttk.Frame(leyenda_frame)
            frame.grid(row=0, column=i, padx=5)
            
            canvas_leyenda = tk.Canvas(frame, width=20, height=20)
            canvas_leyenda.pack(side=tk.LEFT)
            canvas_leyenda.create_rectangle(0, 0, 20, 20, fill=self.colores[tipo])
            
            ttk.Label(frame, text=texto).pack(side=tk.LEFT, padx=2)
        
        metricas_frame = ttk.LabelFrame(main_frame, text="Métricas en Tiempo Real", padding="10")
        metricas_frame.grid(row=0, column=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)
        
        self.metricas_text = tk.Text(metricas_frame, width=35, height=35, font=('Courier', 9))
        self.metricas_text.pack()
        
        archivos_frame = ttk.LabelFrame(main_frame, text="Archivos Activos", padding="10")
        archivos_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        self.lista_archivos = tk.Text(archivos_frame, height=8, font=('Courier', 9))
        self.lista_archivos.pack(fill=tk.BOTH, expand=True)
    
    def obtener_bloque_desde_posicion(self, x, y):
        filas = 33
        columnas = 60
        tamaño_bloque = 15
        
        col = x // tamaño_bloque
        fila = y // tamaño_bloque
        
        if col >= columnas or fila >= filas or col < 0 or fila < 0:
            return None
        
        num_bloque = fila * columnas + col
        
        if num_bloque >= self.sistema.total_bloques:
            return None
        
        return num_bloque
    
    def click_bloque(self, event):
        num_bloque = self.obtener_bloque_desde_posicion(event.x, event.y)
        
        if num_bloque is None:
            return
        
        if self.esquema_var.get() == 'contigua':
            if self.sistema.bloques[num_bloque] == 'libre':
                if num_bloque in self.bloques_seleccionados:
                    self.bloques_seleccionados.remove(num_bloque)
                else:
                    self.bloques_seleccionados.append(num_bloque)
                self.actualizar_visualizacion()
    
    def doble_click_bloque(self, event):
        num_bloque = self.obtener_bloque_desde_posicion(event.x, event.y)
        
        if num_bloque is None:
            return
        
        info = self.sistema.obtener_info_bloque(num_bloque)
        
        if info:
            if self.tooltip:
                self.tooltip.destroy()
            
            self.tooltip = tk.Toplevel(self.root)
            self.tooltip.wm_overrideredirect(True)
            self.tooltip.wm_geometry(f"+{event.x_root+15}+{event.y_root+15}")
            
            frame = ttk.Frame(self.tooltip, relief=tk.SOLID, borderwidth=2)
            frame.pack()
            
            tk.Label(frame, text=f"📦 BLOQUE #{info['numero']}", 
                    font=('Arial', 11, 'bold'), bg='#FFFFDD').pack(anchor=tk.W, padx=8, pady=4)
            
            ttk.Separator(frame, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=5)
            
            tk.Label(frame, text=f"Estado: {info['estado']}", 
                    bg='#FFFFDD', anchor=tk.W).pack(anchor=tk.W, padx=8, pady=2)
            
            if info['archivo']:
                tk.Label(frame, text=f"Archivo: {info['archivo']}", 
                        bg='#FFFFDD', anchor=tk.W).pack(anchor=tk.W, padx=8, pady=2)
                
                if 'esquema' in info:
                    tk.Label(frame, text=f"Esquema: {info['esquema'].capitalize()}", 
                            bg='#FFFFDD', anchor=tk.W).pack(anchor=tk.W, padx=8, pady=2)
                
                if 'tipo' in info:
                    tk.Label(frame, text=f"Tipo: {info['tipo']}", 
                            bg='#FFFFDD', anchor=tk.W).pack(anchor=tk.W, padx=8, pady=2)
                
                if 'posicion' in info:
                    tk.Label(frame, text=f"Posición: {info['posicion']}/{info['bloques_totales']}", 
                            bg='#FFFFDD', anchor=tk.W).pack(anchor=tk.W, padx=8, pady=2)
                
                if 'tamaño_archivo' in info:
                    tk.Label(frame, text=f"Tamaño: {info['tamaño_archivo']} bloques", 
                            bg='#FFFFDD', anchor=tk.W).pack(anchor=tk.W, padx=8, pady=2)
            
            tk.Label(frame, text="[Clic para cerrar]", 
                    font=('Arial', 8, 'italic'), bg='#FFFFDD', fg='gray').pack(anchor=tk.W, padx=8, pady=4)
            
            self.tooltip.bind('<Button-1>', lambda e: self.tooltip.destroy())
    
    def hover_bloque(self, event):
        num_bloque = self.obtener_bloque_desde_posicion(event.x, event.y)
        
        if num_bloque != self.bloque_hover:
            self.bloque_hover = num_bloque
            self.actualizar_visualizacion()
    
    def leave_canvas(self, event):
        self.bloque_hover = None
        self.actualizar_visualizacion()
    
    def limpiar_seleccion(self):
        self.bloques_seleccionados = []
        self.actualizar_visualizacion()
    
    def crear_archivo(self):
        try:
            tamaño = int(self.tamaño_var.get())
            if tamaño <= 0 or tamaño > 200:
                messagebox.showerror("Error", "Tamaño debe estar entre 1 y 200")
                return
        except ValueError:
            messagebox.showerror("Error", "Tamaño inválido")
            return
        
        self.contador_archivos += 1
        nombre = f"archivo_{self.contador_archivos}"
        esquema = self.esquema_var.get()
        
        if esquema == 'contigua':
            if self.bloques_seleccionados:
                exito, msg = self.sistema.crear_archivo_contiguo(nombre, tamaño, self.bloques_seleccionados.copy())
                self.bloques_seleccionados = []
            else:
                exito, msg = self.sistema.crear_archivo_contiguo(nombre, tamaño)
        elif esquema == 'enlazada':
            exito, msg = self.sistema.crear_archivo_enlazado(nombre, tamaño)
        else:
            exito, msg = self.sistema.crear_archivo_indexado(nombre, tamaño)
        
        if exito:
            messagebox.showinfo("Éxito", msg)
        else:
            messagebox.showerror("Error", msg)
            self.contador_archivos -= 1
        
        self.actualizar_visualizacion()
    
    def crear_archivo_aleatorio(self):
        tamaño = random.randint(1, 100)
        self.tamaño_var.set(str(tamaño))
        self.crear_archivo()
    
    def leer_archivo(self, modo):
        if not self.sistema.archivos:
            messagebox.showwarning("Advertencia", "No hay archivos para leer")
            return
        
        nombres = list(self.sistema.archivos.keys())
        
        def callback(nombre):
            if nombre:
                exito, msg = self.sistema.leer_archivo(nombre, modo)
                if exito:
                    messagebox.showinfo("Éxito", msg)
                else:
                    messagebox.showerror("Error", msg)
                self.actualizar_visualizacion()
        
        VentanaBusquedaArchivo(self.root, nombres, f"Leer Archivo ({modo})", callback)
    
    def eliminar_archivo(self):
        if not self.sistema.archivos:
            messagebox.showwarning("Advertencia", "No hay archivos para eliminar")
            return
        
        nombres = list(self.sistema.archivos.keys())
        
        def callback(nombre):
            if nombre:
                exito, msg = self.sistema.eliminar_archivo(nombre)
                if exito:
                    messagebox.showinfo("Éxito", msg)
                else:
                    messagebox.showerror("Error", msg)
                self.actualizar_visualizacion()
        
        VentanaBusquedaArchivo(self.root, nombres, "Eliminar Archivo", callback)
    
    def compactar(self):
        exito, msg, movimientos = self.sistema.compactar()
        
        if movimientos:
            ventana_compactar = tk.Toplevel(self.root)
            ventana_compactar.title("Compactación en Progreso")
            ventana_compactar.geometry("500x400")
            
            texto = tk.Text(ventana_compactar, font=('Courier', 9), wrap=tk.WORD)
            texto.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            texto.insert(tk.END, "═══════════════════════════════════\n")
            texto.insert(tk.END, "    PROCESO DE COMPACTACIÓN\n")
            texto.insert(tk.END, "═══════════════════════════════════\n\n")
            
            for i, mov in enumerate(movimientos, 1):
                texto.insert(tk.END, f"📦 Archivo: {mov['nombre']}\n")
                texto.insert(tk.END, f"   Origen:  bloques {mov['origen'][0]}-{mov['origen'][-1]}\n")
                texto.insert(tk.END, f"   Destino: bloques {mov['destino'][0]}-{mov['destino'][-1]}\n")
                texto.insert(tk.END, f"   Movimiento: {mov['origen'][0]} → {mov['destino'][0]}\n")
                texto.insert(tk.END, f"   Distancia: {abs(mov['destino'][0] - mov['origen'][0])} bloques\n\n")
            
            texto.insert(tk.END, "═══════════════════════════════════\n")
            texto.insert(tk.END, f"Total de archivos movidos: {len(movimientos)}\n")
            texto.insert(tk.END, msg + "\n")
            
            texto.config(state=tk.DISABLED)
            
            ttk.Button(ventana_compactar, text="Cerrar", command=ventana_compactar.destroy).pack(pady=10)
        
        self.actualizar_visualizacion()
        
        if not movimientos:
            messagebox.showinfo("Compactación", "No hay archivos contiguos para compactar")
    
    def limpiar_disco(self):
        if messagebox.askyesno("Confirmar", "¿Está seguro de limpiar todo el disco?"):
            self.sistema.limpiar()
            self.contador_archivos = 0
            self.bloques_seleccionados = []
            messagebox.showinfo("Éxito", "Disco limpiado")
            self.actualizar_visualizacion()
    
    def prueba_mezcla(self):
        self.sistema.limpiar()
        self.contador_archivos = 0
        self.bloques_seleccionados = []
        
        esquemas = ['contigua', 'enlazada', 'indexada']
        total_archivos = 50
        
        for i in range(total_archivos):
            prob = random.random()
            if prob < 0.6:
                tamaño = random.randint(1, 10)
            elif prob < 0.9:
                tamaño = random.randint(11, 40)
            else:
                tamaño = random.randint(41, 150)
            
            esquema = random.choice(esquemas)
            self.esquema_var.set(esquema)
            self.tamaño_var.set(str(tamaño))
            self.crear_archivo()
            self.root.update()
        
        messagebox.showinfo("Prueba 1 Completada", 
                           f"Se crearon {len(self.sistema.archivos)} archivos con mezcla de tamaños")
    
    def prueba_patrones(self):
        if not self.sistema.archivos:
            messagebox.showwarning("Advertencia", "Primero cree algunos archivos")
            return
        
        nombres = list(self.sistema.archivos.keys())
        accesos = 30
        
        for _ in range(accesos):
            nombre = random.choice(nombres)
            modo = random.choice(['secuencial', 'aleatorio'])
            self.sistema.leer_archivo(nombre, modo)
        
        self.actualizar_visualizacion()
        messagebox.showinfo("Prueba 2 Completada", 
                           f"Se realizaron {accesos} accesos de lectura")
    
    def prueba_estres(self):
        self.sistema.limpiar()
        self.contador_archivos = 0
        self.bloques_seleccionados = []
        
        esquemas = ['contigua', 'enlazada', 'indexada']
        operaciones = 1000
        creados = 0
        eliminados = 0
        
        for i in range(operaciones):
            prob = random.random()
            
            if prob < 0.7:
                tamaño = random.randint(1, 50)
                esquema = random.choice(esquemas)
                
                self.contador_archivos += 1
                nombre = f"archivo_{self.contador_archivos}"
                
                if esquema == 'contigua':
                    exito, _ = self.sistema.crear_archivo_contiguo(nombre, tamaño)
                elif esquema == 'enlazada':
                    exito, _ = self.sistema.crear_archivo_enlazado(nombre, tamaño)
                else:
                    exito, _ = self.sistema.crear_archivo_indexado(nombre, tamaño)
                
                if exito:
                    creados += 1
                else:
                    self.contador_archivos -= 1
            else:
                if self.sistema.archivos:
                    nombre = random.choice(list(self.sistema.archivos.keys()))
                    exito, _ = self.sistema.eliminar_archivo(nombre)
                    if exito:
                        eliminados += 1
            
            if i % 100 == 0:
                self.actualizar_visualizacion()
                self.root.update()
        
        self.actualizar_visualizacion()
        
        messagebox.showinfo("Prueba 3 Completada", 
                           f"1000 operaciones completadas\n"
                           f"Archivos creados: {creados}\n"
                           f"Archivos eliminados: {eliminados}\n"
                           f"Archivos finales: {len(self.sistema.archivos)}")
    
    def mostrar_graficos(self):
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 8))
        fig.suptitle('Análisis Comparativo de Esquemas de Asignación', fontsize=14, fontweight='bold')
        
        esquemas = ['Contigua', 'Enlazada', 'Indexada']
        tiempos = []
        for esquema in ['contigua', 'enlazada', 'indexada']:
            if self.sistema.metricas[esquema]['tiempos']:
                tiempos.append(sum(self.sistema.metricas[esquema]['tiempos']) / 
                             len(self.sistema.metricas[esquema]['tiempos']) * 1000)
            else:
                tiempos.append(0)
        
        ax1.bar(esquemas, tiempos, color=['#00E2F7', '#FF8C00', '#C8A2E0'])
        ax1.set_ylabel('Tiempo promedio (ms)')
        ax1.set_title('Tiempo Promedio de Operaciones')
        ax1.grid(axis='y', alpha=0.3)
        
        distribucion = defaultdict(int)
        for archivo in self.sistema.archivos.values():
            distribucion[archivo.esquema] += 1
        
        if distribucion:
            ax2.pie([distribucion.get('contigua', 0), 
                    distribucion.get('enlazada', 0), 
                    distribucion.get('indexada', 0)],
                   labels=esquemas,
                   colors=['#00E2F7', '#FF8C00', '#C8A2E0'],
                   autopct='%1.1f%%',
                   startangle=90)
            ax2.set_title('Distribución de Archivos')
        
        uso_datos = [
            self.sistema.bloques_libres(),
            self.sistema.total_bloques - self.sistema.bloques_libres()
        ]
        ax3.bar(['Libres', 'Ocupados'], uso_datos, color=['#90EE90', '#DC143C'])
        ax3.set_ylabel('Bloques')
        ax3.set_title('Uso del Espacio')
        ax3.grid(axis='y', alpha=0.3)
        
        frag_externa = self.sistema.calcular_fragmentacion_externa()
        frag_interna = self.sistema.calcular_fragmentacion_interna()
        
        ax4.bar(['Externa', 'Interna'], [frag_externa, frag_interna], 
               color=['#FF6347', '#FFA07A'])
        ax4.set_ylabel('Nivel de fragmentación')
        ax4.set_title('Fragmentación del Sistema')
        ax4.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.show()
    
    def dibujar_flechas_enlazado(self, bloques):
        filas = 33
        columnas = 60
        tamaño_bloque = 15
        
        for i in range(len(bloques) - 1):
            bloque_actual = bloques[i]
            bloque_siguiente = bloques[i + 1]
            
            fila1 = bloque_actual // columnas
            col1 = bloque_actual % columnas
            x1 = col1 * tamaño_bloque + tamaño_bloque // 2
            y1 = fila1 * tamaño_bloque + tamaño_bloque // 2
            
            fila2 = bloque_siguiente // columnas
            col2 = bloque_siguiente % columnas
            x2 = col2 * tamaño_bloque + tamaño_bloque // 2
            y2 = fila2 * tamaño_bloque + tamaño_bloque // 2
            
            self.canvas.create_line(x1, y1, x2, y2, arrow=tk.LAST, fill='red', width=2)
    
    def dibujar_flechas_indexado(self, bloque_indice, bloques_datos):
        filas = 33
        columnas = 60
        tamaño_bloque = 15
        
        fila_idx = bloque_indice // columnas
        col_idx = bloque_indice % columnas
        x_idx = col_idx * tamaño_bloque + tamaño_bloque // 2
        y_idx = fila_idx * tamaño_bloque + tamaño_bloque // 2
        
        for bloque in bloques_datos:
            fila = bloque // columnas
            col = bloque % columnas
            x = col * tamaño_bloque + tamaño_bloque // 2
            y = fila * tamaño_bloque + tamaño_bloque // 2
            
            self.canvas.create_line(x_idx, y_idx, x, y, arrow=tk.LAST, fill='purple', width=2)
    
    def actualizar_visualizacion(self):
        self.canvas.delete('all')
        
        filas = 33
        columnas = 60
        tamaño_bloque = 15
        
        archivo_hover = None
        if self.bloque_hover is not None:
            info = self.sistema.obtener_info_bloque(self.bloque_hover)
            if info and info['archivo']:
                archivo_hover = info['archivo']
        
        for i in range(self.sistema.total_bloques):
            fila = i // columnas
            col = i % columnas
            
            x1 = col * tamaño_bloque
            y1 = fila * tamaño_bloque
            x2 = x1 + tamaño_bloque
            y2 = y1 + tamaño_bloque
            
            estado = self.sistema.bloques[i]
            
            if i in self.bloques_seleccionados:
                color = self.colores['seleccion_manual']
            elif estado == 'libre':
                color = self.colores['libre']
            elif estado.startswith('contiguo'):
                nombre_archivo = estado.split('_', 1)[1] if '_' in estado else None
                if nombre_archivo == archivo_hover:
                    color = self.colores['seleccionado']
                else:
                    color = self.colores['contiguo']
            elif estado.startswith('enlazado'):
                color = self.colores['enlazado']
            elif estado.startswith('indexado'):
                color = self.colores['indexado']
            elif estado.startswith('indice'):
                color = self.colores['indice']
            else:
                color = self.colores['libre']
            
            self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline='gray')
        
        if archivo_hover and archivo_hover in self.sistema.archivos:
            archivo = self.sistema.archivos[archivo_hover]
            
            if archivo.esquema == 'enlazada':
                self.dibujar_flechas_enlazado(archivo.bloques)
            elif archivo.esquema == 'indexada':
                self.dibujar_flechas_indexado(archivo.bloque_indice, archivo.bloques)
        
        self.metricas_text.delete('1.0', tk.END)
        
        metricas_texto = "  ═══════════════════════════════\n"
        metricas_texto += "       MÉTRICAS DEL SISTEMA\n"
        metricas_texto += "  ═══════════════════════════════\n\n"
        
        metricas_texto += "  📊 ESTADÍSTICAS GENERALES\n"
        metricas_texto += "  ─────────────────────────────\n"
        metricas_texto += f"  Archivos activos: {len(self.sistema.archivos)}\n"
        metricas_texto += f"  Bloques libres: {self.sistema.bloques_libres()}/{self.sistema.total_bloques}\n"
        metricas_texto += f"  Uso del disco: {((self.sistema.total_bloques - self.sistema.bloques_libres()) / self.sistema.total_bloques * 100):.1f}%\n"
        metricas_texto += f"  Bloques seleccionados: {len(self.bloques_seleccionados)}\n\n"
        
        frag_ext = self.sistema.calcular_fragmentacion_externa()
        frag_int = self.sistema.calcular_fragmentacion_interna()
        
        metricas_texto += "  🔧 FRAGMENTACIÓN\n"
        metricas_texto += "  ─────────────────────────────\n"
        metricas_texto += f"  Externa: {frag_ext} fragmentos\n"
        metricas_texto += f"  Interna: {frag_int:.2f} bloques\n\n"
        
        metricas_texto += "  ⏱️  TIEMPOS PROMEDIO (ms)\n"
        metricas_texto += "  ─────────────────────────────\n"
        
        for esquema in ['contigua', 'enlazada', 'indexada']:
            if self.sistema.metricas[esquema]['tiempos']:
                promedio = sum(self.sistema.metricas[esquema]['tiempos']) / len(self.sistema.metricas[esquema]['tiempos'])
                metricas_texto += f"  {esquema.capitalize():12}: {promedio*1000:.3f} ms\n"
            else:
                metricas_texto += f"  {esquema.capitalize():12}: N/A\n"
        
        metricas_texto += "\n"
        
        metricas_texto += "  📁 ARCHIVOS POR ESQUEMA\n"
        metricas_texto += "  ─────────────────────────────\n"
        
        dist = {'contigua': 0, 'enlazada': 0, 'indexada': 0}
        for archivo in self.sistema.archivos.values():
            dist[archivo.esquema] += 1
        
        for esquema in ['contigua', 'enlazada', 'indexada']:
            metricas_texto += f"  {esquema.capitalize():12}: {dist[esquema]} archivos\n"
        
        metricas_texto += "\n"
        
        metricas_texto += "  🔍 ACCESOS REALIZADOS\n"
        metricas_texto += "  ─────────────────────────────\n"
        
        for esquema in ['contigua', 'enlazada', 'indexada']:
            total = len(self.sistema.metricas[esquema]['accesos'])
            metricas_texto += f"  {esquema.capitalize():12}: {total} accesos\n"
        
        self.metricas_text.insert('1.0', metricas_texto)
        
        self.lista_archivos.delete('1.0', tk.END)
        
        if self.sistema.archivos:
            archivos_texto = f"{'Nombre':<15} {'Esquema':<12} {'Tamaño':<8} {'Bloques'}\n"
            archivos_texto += "─" * 70 + "\n"
            
            for nombre, archivo in sorted(self.sistema.archivos.items()):
                bloques_info = f"[{archivo.bloques[0]}..."
                if len(archivo.bloques) > 1:
                    bloques_info += f"{archivo.bloques[-1]}]"
                else:
                    bloques_info += "]"
                
                if archivo.esquema == 'indexada':
                    bloques_info += f" (idx:{archivo.bloque_indice})"
                
                archivos_texto += f"{nombre:<15} {archivo.esquema:<12} {archivo.tamaño:<8} {bloques_info}\n"
            
            self.lista_archivos.insert('1.0', archivos_texto)
        else:
            self.lista_archivos.insert('1.0', "No hay archivos en el sistema")

if __name__ == "__main__":
    root = tk.Tk()
    app = InterfazGrafica(root)
    root.mainloop()