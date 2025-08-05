import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, date
import threading
import queue
import openpyxl
from tkcalendar import DateEntry

from client import SunatExchangeRateClient
from exceptions import SunatExchangeException

class ModernExchangeRateApp(tk.Tk):
    """Aplicación para consultar el tipo de cambio de SUNAT."""
    
    def __init__(self):
        super().__init__()
        self.title("SUNAT - Tipo de Cambio USD/PEN")
        self.geometry("900x700")
        self.minsize(800, 600)
            
        # Variables de la aplicación
        self.client = SunatExchangeRateClient()
        self.query_queue = queue.Queue()
        self.results_data = []
        
        # Configurar estilo personalizado
        self._setup_styles()
        
        # Crear interfaz
        self._create_modern_widgets()
        
        # Centrar ventana
        self._center_window()
        
        # Procesar cola de resultados
        self.after(100, self._process_queue)

    def _setup_styles(self):
        """Configurar estilos personalizados para la aplicación."""
        style = ttk.Style()
        
        # Colores modernos
        self.colors = {
            'primary': '#2196F3',      # Azul Material
            'secondary': '#FFC107',    # Ámbar
            'success': '#4CAF50',      # Verde
            'danger': '#F44336',       # Rojo
            'dark': '#212121',         # Gris oscuro
            'light': '#FAFAFA',        # Gris claro
            'accent': '#FF5722'        # Naranja
        }
        
        # Configurar estilos personalizados
        style.configure("Title.TLabel", font=("Segoe UI", 18, "bold"))
        style.configure("Subtitle.TLabel", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 11, "bold"))
        style.configure("Modern.TButton", font=("Segoe UI", 10))
        style.configure("Action.TButton", font=("Segoe UI", 10, "bold"))
        
    def _center_window(self):
        """Centrar la ventana en la pantalla."""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')

    def _create_modern_widgets(self):
        """Crear interfaz moderna con mejor diseño."""
        
        # Frame principal con padding
        main_container = ttk.Frame(self)
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Header de la aplicación
        self._create_header(main_container)
        
        # Contenedor de contenido
        content_container = ttk.Frame(main_container)
        content_container.pack(fill=tk.BOTH, expand=True, pady=(20, 0))
        
        # Panel izquierdo - Consultas
        left_panel = ttk.Frame(content_container)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))
        
        # Panel derecho - Resultados
        right_panel = ttk.Frame(content_container)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self._create_query_panel(left_panel)
        self._create_results_panel(right_panel)
        self._create_status_bar()

    def _create_header(self, parent):
        """Crear header moderno de la aplicación."""
        header_frame = ttk.Frame(parent)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Título principal
        title_label = ttk.Label(
            header_frame, 
            text="💱 SUNAT Tipo de Cambio",
            style="Title.TLabel"
        )
        title_label.pack(anchor=tk.W)
        
        # Subtítulo
        subtitle_label = ttk.Label(
            header_frame,
            text="Consulta tipos de cambio USD/PEN oficiales",
            style="Subtitle.TLabel"
        )
        subtitle_label.pack(anchor=tk.W, pady=(5, 0))
        
        # Línea separadora
        separator = ttk.Separator(header_frame, orient=tk.HORIZONTAL)
        separator.pack(fill=tk.X, pady=(15, 0))

    def _create_query_panel(self, parent):
        """Crear panel de consultas mejorado."""
        # Frame principal del panel
        query_frame = ttk.LabelFrame(parent, text="📅 Consulta de Fechas", padding=20)
        query_frame.pack(fill=tk.BOTH)
        
        # Configurar grid
        query_frame.columnconfigure(0, weight=1)
        
        # Fecha de inicio
        ttk.Label(query_frame, text="Fecha de Inicio:", style="Header.TLabel").grid(
            row=0, column=0, sticky=tk.W, pady=(0, 5)
        )
        
        self.start_date_entry = DateEntry(
            query_frame,
            width=12,
            background='darkblue',
            foreground='white',
            borderwidth=2,
            date_pattern='yyyy-mm-dd',
            font=("Segoe UI", 10)
        )
        self.start_date_entry.grid(row=1, column=0, sticky=tk.EW, pady=(0, 15))
        
        # Fecha de fin
        ttk.Label(query_frame, text="Fecha de Fin (opcional):", style="Header.TLabel").grid(
            row=2, column=0, sticky=tk.W, pady=(0, 5)
        )
        
        self.end_date_entry = DateEntry(
            query_frame,
            width=12,
            background='darkblue',
            foreground='white',
            borderwidth=2,
            date_pattern='yyyy-mm-dd',
            font=("Segoe UI", 10)
        )
        self.end_date_entry.grid(row=3, column=0, sticky=tk.EW, pady=(0, 20))
        
        # Botones de acción
        button_frame = ttk.Frame(query_frame)
        button_frame.grid(row=4, column=0, sticky=tk.EW, pady=(10, 0))
        button_frame.columnconfigure(0, weight=1)
        
        self.query_button = ttk.Button(
            button_frame,
            text="🔍 Consultar",
            command=self._run_query,
            style="Action.TButton"
        )
        self.query_button.pack(fill=tk.X, pady=(0, 10))
        
        # Botón de consulta rápida (hoy)
        today_button = ttk.Button(
            button_frame,
            text="📊 Consultar Hoy",
            command=self._query_today,
            style="Modern.TButton"
        )
        today_button.pack(fill=tk.X, pady=(0, 10))
        
        # Botón de limpiar
        clear_button = ttk.Button(
            button_frame,
            text="🧹 Limpiar Resultados",
            command=self._clear_results,
            style="Modern.TButton"
        )
        clear_button.pack(fill=tk.X)
        
        # Panel de información
        info_frame = ttk.LabelFrame(query_frame, text="ℹ️ Información", padding=15)
        info_frame.grid(row=5, column=0, sticky=tk.EW, pady=(20, 0))
        
        info_text = ttk.Label(
            info_frame,
            text="• Consulta tipos de cambio oficiales\n• Formato de fecha: YYYY-MM-DD\n• Rango máximo: 1 año\n• Datos de SUNAT",
            justify=tk.LEFT,
            font=("Segoe UI", 9)
        )
        info_text.pack(anchor=tk.W)

    def _create_results_panel(self, parent):
        """Crear panel de resultados mejorado."""
        results_frame = ttk.LabelFrame(parent, text="📋 Resultados", padding=15)
        results_frame.pack(fill=tk.BOTH, expand=True)
        
        # Toolbar de resultados
        toolbar_frame = ttk.Frame(results_frame)
        toolbar_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Contador de resultados
        self.count_label = ttk.Label(toolbar_frame, text="0 registros", font=("Segoe UI", 9))
        self.count_label.pack(side=tk.LEFT)
        
        # Botón de exportar
        self.export_button = ttk.Button(
            toolbar_frame,
            text="📤 Exportar Excel",
            command=self._export_to_excel,
            state=tk.DISABLED,
            style="Modern.TButton"
        )
        self.export_button.pack(side=tk.RIGHT)
        
        # Tabla de resultados con scrollbars
        table_frame = ttk.Frame(results_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        # Configurar Treeview con estilo mejorado
        columns = ("fecha", "compra", "venta")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        # Configurar columnas
        self.tree.heading("fecha", text="📅 Fecha")
        self.tree.heading("compra", text="💵 Compra (S/)")
        self.tree.heading("venta", text="💰 Venta (S/)")
        
        self.tree.column("fecha", anchor=tk.CENTER, width=120, minwidth=100)
        self.tree.column("compra", anchor=tk.E, width=120, minwidth=100)
        self.tree.column("venta", anchor=tk.E, width=120, minwidth=100)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Posicionar elementos
        self.tree.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        # Bind para selección de filas
        self.tree.bind("<<TreeviewSelect>>", self._on_row_select)

    def _create_status_bar(self):
        """Crear barra de estado moderna."""
        status_frame = ttk.Frame(self)
        status_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=20, pady=(10, 20))
        
        # Separator
        separator = ttk.Separator(status_frame, orient=tk.HORIZONTAL)
        separator.pack(fill=tk.X, pady=(0, 10))
        
        # Status bar
        self.status_var = tk.StringVar()
        status_label = ttk.Label(
            status_frame,
            textvariable=self.status_var,
            font=("Segoe UI", 9),
            anchor=tk.W
        )
        status_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Indicador de conexión
        self.connection_label = ttk.Label(
            status_frame,
            text="🟢 Conectado",
            font=("Segoe UI", 9)
        )
        self.connection_label.pack(side=tk.RIGHT)
        
        self.status_var.set("✅ Aplicación lista para usar")

    def _query_today(self):
        """Consultar tipo de cambio de hoy."""
        today = date.today()
        self.start_date_entry.set_date(today)
        self.end_date_entry.set_date(today)
        self._run_query()

    def _clear_results(self):
        """Limpiar resultados de la tabla."""
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.results_data = []
        self._update_ui_state()
        self.status_var.set("🧹 Resultados limpiados")

    def _run_query(self):
        """Ejecutar consulta con validaciones mejoradas."""
        try:
            start_date = self.start_date_entry.get_date()
            end_date = self.end_date_entry.get_date()
        except Exception as e:
            messagebox.showerror("Error de Fecha", "Por favor, seleccione fechas válidas.")
            return
        
        if start_date > end_date:
            messagebox.showerror("Error de Rango", "La fecha de inicio no puede ser posterior a la fecha de fin.")
            return
        
        # Validar rango máximo (1 año)
        if (end_date - start_date).days > 365:
            messagebox.showwarning("Rango Extenso", "El rango seleccionado es muy extenso. Se recomienda consultar períodos menores a 1 año.")
        
        self._disable_query_controls()
        self.status_var.set(f"🔍 Consultando desde {start_date} hasta {end_date}...")
        self.connection_label.config(text="🟡 Consultando...")
        
        # Ejecutar en hilo separado
        threading.Thread(
            target=self._fetch_data, 
            args=(datetime.combine(start_date, datetime.min.time()), 
                  datetime.combine(end_date, datetime.min.time())), 
            daemon=True
        ).start()

    def _fetch_data(self, start_date, end_date):
        try:
            if start_date == end_date:
                data = [self.client.get_by_date(start_date)]
            else:
                data = self.client.get_by_range(start_date, end_date)
            self.query_queue.put({"success": True, "data": data})
        except SunatExchangeException as e:
            self.query_queue.put({"success": False, "error": str(e)})

    def _process_queue(self):
        """Procesar resultados de la consulta."""
        try:
            message = self.query_queue.get_nowait()
            self._enable_query_controls()
            self.connection_label.config(text="🟢 Conectado")
            
            if message["success"]:
                self.results_data = message["data"]
                self._update_table()
                
                if not self.results_data:
                    self.status_var.set("⚠️ No se encontraron resultados para el rango especificado")
                    messagebox.showinfo("Sin Resultados", "No se encontró tipo de cambio en las fechas consultadas.")
                else:
                    self.status_var.set(f"✅ Consulta exitosa - {len(self.results_data)} registros encontrados")
            else:
                self.status_var.set("❌ Error en la consulta")
                self.connection_label.config(text="🔴 Error")
                messagebox.showerror("Error de Consulta", message["error"])
                
        except queue.Empty:
            pass
        finally:
            self.after(100, self._process_queue)

    def _update_table(self):
        """Actualizar tabla con datos mejorados."""
        # Limpiar tabla
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Poblar con nuevos datos
        for i, item in enumerate(self.results_data):            
            # Insertar fila con colores alternados
            tags = ("even",) if i % 2 == 0 else ("odd",)
            
            self.tree.insert("", tk.END, values=(
                item['date'],
                f"{item['buy']:.3f}",
                f"{item['sell']:.3f}",
            ), tags=tags)
        
        # Configurar colores de filas
        self.tree.tag_configure("even", background="#f0f0f0")
        self.tree.tag_configure("odd", background="white")
        
        self._update_ui_state()

    def _update_ui_state(self):
        """Actualizar estado de la interfaz."""
        has_data = bool(self.results_data)
        self.export_button.config(state=tk.NORMAL if has_data else tk.DISABLED)
        self.count_label.config(text=f"{len(self.results_data)} registros")

    def _disable_query_controls(self):
        """Deshabilitar controles durante consulta."""
        self.query_button.config(state=tk.DISABLED)

    def _enable_query_controls(self):
        """Habilitar controles después de consulta."""
        self.query_button.config(state=tk.NORMAL)

    def _on_row_select(self, event):
        """Manejar selección de filas."""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            values = item['values']
            self.status_var.set(f"📊 Seleccionado: {values[0]} - Compra: {values[1]} - Venta: {values[2]}")

    def _export_to_excel(self):
        """Exportar datos a Excel con formato mejorado."""
        if not self.results_data:
            return
        
        filepath = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Archivos de Excel", "*.xlsx"), ("Todos los archivos", "*.*")],
            title="Exportar a Excel",
        )
        
        if not filepath:
            return
        
        try:
            workbook = openpyxl.Workbook()
            sheet = workbook.active
            sheet.title = "Tipo de Cambio SUNAT"
            
            # Escribir metadata
            sheet.append(["Reporte de Tipo de Cambio SUNAT"])
            sheet.append([f"Generado el: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"])
            sheet.append([])  # Línea vacía
            
            # Escribir cabeceras
            headers = ["Fecha", "Compra (S/)", "Venta (S/)", "Diferencia"]
            sheet.append(headers)
            
            # Escribir datos
            for item in self.results_data:
                difference = round(item['sell'] - item['buy'], 3)
                sheet.append([item['date'], item['buy'], item['sell'], difference])
            
            # Aplicar formato
            from openpyxl.styles import Font, PatternFill, Alignment
            
            # Formato de cabecera
            header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            
            for cell in sheet[4]:  # Fila de cabeceras
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = header_fill
                cell.alignment = Alignment(horizontal="center")
            
            # Ajustar ancho de columnas
            sheet.column_dimensions['A'].width = 12
            sheet.column_dimensions['B'].width = 15
            sheet.column_dimensions['C'].width = 15
            sheet.column_dimensions['D'].width = 15
            
            workbook.save(filepath)
            messagebox.showinfo(
                "Exportación Exitosa", 
                f"✅ Datos exportados correctamente\n📁 {filepath}"
            )
            self.status_var.set("📤 Datos exportados a Excel exitosamente")
            
        except Exception as e:
            messagebox.showerror("Error de Exportación", f"❌ Error al guardar archivo:\n{e}")
            self.status_var.set("❌ Error al exportar datos")

def main():
    """Función principal para ejecutar la aplicación."""
    try:
        app = ModernExchangeRateApp()
        app.mainloop()
    except Exception as e:
        print(f"Error al iniciar la aplicación: {e}")

if __name__ == '__main__':
    main()