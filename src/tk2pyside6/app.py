import sys
import os
import re
from pathlib import Path
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                               QHBoxLayout, QPushButton, QTextEdit, QFileDialog,
                               QLabel, QSplitter, QTreeWidget, QTreeWidgetItem,
                               QProgressBar, QMessageBox, QTabWidget, QComboBox)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont, QSyntaxHighlighter, QTextCharFormat, QColor
from views.tabs.about_tab import AboutTab

class TranslationHighlighter(QSyntaxHighlighter):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.highlighting_rules = []
        
        # Reglas para Tkinter
        tkinter_format = QTextCharFormat()
        tkinter_format.setForeground(QColor("blue"))
        tkinter_format.setFontWeight(QFont.Bold)
        self.highlighting_rules.append((r"\b(Tk|Label|Button|Entry|Frame|Canvas|Text|Listbox)\b", tkinter_format))
        
        # Reglas para PySide6
        pyside_format = QTextCharFormat()
        pyside_format.setForeground(QColor("green"))
        pyside_format.setFontWeight(QFont.Bold)
        self.highlighting_rules.append((r"\b(QMainWindow|QLabel|QPushButton|QLineEdit|QWidget|QFrame|QGraphicsView|QTextEdit|QListWidget)\b", pyside_format))
        
        # Reglas para comentarios
        comment_format = QTextCharFormat()
        comment_format.setForeground(QColor("gray"))
        self.highlighting_rules.append((r"#.*", comment_format))

    def highlightBlock(self, text):
        for pattern, format in self.highlighting_rules:
            expression = re.compile(pattern)
            for match in expression.finditer(text):
                start, end = match.span()
                self.setFormat(start, end - start, format)


class TranslationWorker(QThread):
    progress = Signal(int)
    message = Signal(str)
    finished = Signal(dict)
    
    # ===== AQUÍ VAN TUS DICCIONARIOS DE MAPEO =====
    # Mapeo completo de widgets Tkinter a PySide6
    WIDGET_MAPPING = {
        'Tk': 'QMainWindow',
        'Toplevel': 'QDialog',
        'Label': 'QLabel',
        'Button': 'QPushButton',
        'Entry': 'QLineEdit',
        'Frame': 'QFrame',
        'Canvas': 'QGraphicsView',
        'Text': 'QTextEdit',
        'Listbox': 'QListWidget',
        'Scrollbar': 'QScrollBar',
        'Scale': 'QSlider',
        'Menu': 'QMenu',
        'Menubutton': 'QToolButton',
        'Message': 'QLabel',
        'Radiobutton': 'QRadioButton',
        'Checkbutton': 'QCheckBox',
        'Spinbox': 'QSpinBox',
        'LabelFrame': 'QGroupBox',
        'PanedWindow': 'QSplitter',
        'ttk.Progressbar': 'QProgressBar',
        'ttk.Combobox': 'QComboBox',
        'ttk.Treeview': 'QTreeWidget',
        'ttk.Notebook': 'QTabWidget',
        'ttk.Separator': 'QFrame',
        'BitmapImage': 'QLabel',
        'PhotoImage': 'QLabel',
        'OptionMenu': 'QComboBox',
        'tkSimpleDialog.Dialog': 'QDialog',
        'tkFileDialog': 'QFileDialog',
        'tkColorChooser': 'QColorDialog',
        'tkMessageBox': 'QMessageBox',
        'tkinter': 'PySide6',
        'Tkinter': 'PySide6',
        'ttk': 'PySide6.QtWidgets',
        'tkinter.LEFT': 'Qt.AlignLeft',
        'tkinter.RIGHT': 'Qt.AlignRight',
        'tkinter.TOP': 'Qt.AlignTop',
        'tkinter.BOTTOM': 'Qt.AlignBottom',
        'tkinter.CENTER': 'Qt.AlignCenter',
        'tkinter.BOTH': 'QSizePolicy.Expanding',
        'tkinter.X': 'QSizePolicy.Expanding',
        'tkinter.Y': 'QSizePolicy.Expanding',
        'tkinter.HORIZONTAL': 'Qt.Horizontal',
        'tkinter.VERTICAL': 'Qt.Vertical',
        'tkinter.NORMAL': 'True',
        'tkinter.DISABLED': 'False',
        'tkinter.ACTIVE': 'True',
        'tkinter.END': '-1',
    }

    # Mapeo de métodos y propiedades
    METHOD_MAPPING = {
        'pack(': 'setGeometry(',
        'grid(': 'setGeometry(',
        'place(': 'setGeometry(',
        'pack_propagate(': 'setSizePolicy(',
        'grid_propagate(': 'setSizePolicy(',
        '.configure(': '.setStyleSheet(',
        '.config(': '.setStyleSheet(',
        '.cget(': '.',
        '.get(': '.text(',
        '.set(': '.setText(',
        '.insert(': '.insert(',
        '.delete(': '.remove(',
        '.index(': '.find(',
        '.activate(': '.setEnabled(True)',
        '.deactivate(': '.setEnabled(False)',
        '.state(': '.isEnabled()',
        '.bind(': '.connect(',
        '.unbind(': '.disconnect(',
        '.bind_class(': 'QApplication.instance().installEventFilter(',
        '.bind_all(': 'QApplication.instance().installEventFilter(',
        '.title(': '.setWindowTitle(',
        '.geometry(': '.geometry().toString(',
        '.resizable(': '.setSizePolicy(',
        '.iconify(': '.showMinimized(',
        '.deiconify(': '.showNormal(',
        '.withdraw(': '.hide(',
        '.lift(': '.raise_(',
        '.lower(': '.lower(',
        '.focus(': '.setFocus(',
        '.focus_set(': '.setFocus(',
        '.focus_force(': '.setFocus(Qt.StrongFocus)',
        '.add_cascade(': '.addMenu(',
        '.add_command(': '.addAction(',
        '.add_separator(': '.addSeparator(',
        '.add_checkbutton(': '.addAction(',
        '.add_radiobutton(': '.addAction(',
        '.curselection(': '.currentRow(',
        '.size(': '.count(',
        '.see(': '.scrollToItem(',
        '.nearest(': '.indexAt(',
        '.create_line(': 'QGraphicsLineItem(',
        '.create_rectangle(': 'QGraphicsRectItem(',
        '.create_oval(': 'QGraphicsEllipseItem(',
        '.create_polygon(': 'QGraphicsPolygonItem(',
        '.create_text(': 'QGraphicsTextItem(',
        '.create_image(': 'QGraphicsPixmapItem(',
        '.create_window(': 'QGraphicsProxyWidget(',
        '.itemconfigure(': '.setStyleSheet(',
        '.coords(': '.setPos(',
        '.move(': '.setPos(',
        '.delete(': 'scene().removeItem(',
        '.search(': '.find(',
        '.mark_set(': '.setTextCursor(',
        '.mark_gravity(': 'QTextCursor.MoveMode',
        '.dump(': '.toPlainText(',
        '.compare(': '.text().compare(',
        '.set(': '.setValue(',
        '.get(': '.value(',
    }

    # Mapeo de propiedades
    PROPERTY_MAPPING = {
        'text=': 'setText(',
        'textvariable=': 'textChanged.connect(',
        'command=': 'clicked.connect(',
        'variable=': 'toggled.connect(',
        'value=': 'setValue(',
        'from_=': 'setMinimum(',
        'to=': 'setMaximum(',
        'orient=': 'setOrientation(',
        'width=': 'setFixedWidth(',
        'height=': 'setFixedHeight(',
        'bg=': 'setStyleSheet("background-color:',
        'background=': 'setStyleSheet("background-color:',
        'fg=': 'setStyleSheet("color:',
        'foreground=': 'setStyleSheet("color:',
        'font=': 'setFont(',
        'relief=': 'setFrameStyle(',
        'borderwidth=': 'setLineWidth(',
        'padx=': 'setContentsMargins(',
        'pady=': 'setContentsMargins(',
        'anchor=': 'setAlignment(',
        'justify=': 'setAlignment(',
        'wraplength=': 'setWordWrap(True); setMaximumWidth(',
        'state=': 'setEnabled(',
        'cursor=': 'setCursor(',
        'takefocus=': 'setFocusPolicy(',
        'selectbackground=': 'setStyleSheet("selection-background-color:',
        'selectforeground=': 'setStyleSheet("selection-color:',
        'showvalue=': 'setTextVisible(',
        'sliderlength=': 'setFixedHeight(',
        'troughcolor=': 'setStyleSheet("background:',
        'selectmode=': 'setSelectionMode(',
        'setgrid=': 'QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)',
        'spacing1=': 'setTextMargin(',
        'spacing2=': 'setWordSpacing(',
        'spacing3=': 'setLineHeight(',
        'tabs=': 'setTabStopDistance(',
        'wrap=': 'setLineWrapMode(',
        'scrollregion=': 'setSceneRect(',
        'xscrollincrement=': 'horizontalScrollBar().setSingleStep(',
        'yscrollincrement=': 'verticalScrollBar().setSingleStep(',
        'menu=': 'setMenuBar(',
        'title=': 'setWindowTitle(',
        'iconbitmap=': 'setWindowIcon(',
    }

    # Mapeo de eventos
    EVENT_MAPPING = {
        '<Button-1>': 'mousePressEvent',
        '<ButtonPress-1>': 'mousePressEvent',
        '<B1-Motion>': 'mouseMoveEvent',
        '<ButtonRelease-1>': 'mouseReleaseEvent',
        '<Double-Button-1>': 'mouseDoubleClickEvent',
        '<Enter>': 'enterEvent',
        '<Leave>': 'leaveEvent',
        '<MouseWheel>': 'wheelEvent',
        '<KeyPress>': 'keyPressEvent',
        '<Key>': 'keyPressEvent',
        '<KeyRelease>': 'keyReleaseEvent',
        '<Return>': 'returnPressed',
        '<Tab>': 'tabPressed',
        '<Shift-Tab>': 'backtabPressed',
        '<FocusIn>': 'focusInEvent',
        '<FocusOut>': 'focusOutEvent',
        '<Configure>': 'resizeEvent',
        '<Map>': 'showEvent',
        '<Unmap>': 'hideEvent',
        '<Destroy>': 'closeEvent',
        '<Visibility>': 'showEvent',
        '<Drag>': 'dragEnterEvent',
        '<Drop>': 'dropEvent',
        '<Select>': 'itemSelectionChanged',
        '<ListboxSelect>': 'itemSelectionChanged',
        '<<ListboxSelect>>': 'itemSelectionChanged',
        '<Activate>': 'activated',
        '<<ComboboxSelected>>': 'currentIndexChanged',
        '<<NotebookTabChanged>>': 'currentChanged',
        '<<Modified>>': 'textChanged',
        '<<Selection>>': 'selectionChanged',
        '<<Scroll>>': 'valueChanged',
    }

    # Mapeo de variables Tkinter
    VARIABLE_MAPPING = {
        'StringVar': 'QString',
        'IntVar': 'int',
        'DoubleVar': 'float',
        'BooleanVar': 'bool',
        'Variable': 'QVariant',
    }

    # Mapeo de cursores
    CURSOR_MAPPING = {
        'arrow': 'Qt.ArrowCursor',
        'watch': 'Qt.WaitCursor',
        'crosshair': 'Qt.CrossCursor',
        'hand2': 'Qt.PointingHandCursor',
        'pencil': 'Qt.CrossCursor',
        'xterm': 'Qt.IBeamCursor',
        'plus': 'Qt.CrossCursor',
        'circle': 'Qt.ForbiddenCursor',
        'sizing': 'Qt.SizeAllCursor',
        'spider': 'Qt.BusyCursor',
        'spraycan': 'Qt.PointingHandCursor',
    }

    # Mapeo de estilos de relieve
    RELIEF_MAPPING = {
        'flat': 'QFrame.NoFrame',
        'raised': 'QFrame.Raised',
        'sunken': 'QFrame.Sunken',
        'ridge': 'QFrame.Raised',
        'groove': 'QFrame.Sunken',
        'solid': 'QFrame.Box',
    }

    # Mapeo de modos de selección
    SELECTION_MODE_MAPPING = {
        'single': 'QAbstractItemView.SingleSelection',
        'browse': 'QAbstractItemView.SingleSelection',
        'multiple': 'QAbstractItemView.MultiSelection',
        'extended': 'QAbstractItemView.ExtendedSelection',
    }

    # Mapeo de modos de wrap de texto
    WRAP_MODE_MAPPING = {
        'none': 'QTextEdit.NoWrap',
        'char': 'QTextEdit.FixedPixelWidth',
        'word': 'QTextEdit.WordWrap',
    }

    # Mapeo para ttk styles a QSS
    STYLE_MAPPING = {
        'TButton': 'QPushButton',
        'TLabel': 'QLabel',
        'TEntry': 'QLineEdit',
        'TFrame': 'QFrame',
        'TLabelframe': 'QGroupBox',
        'TCheckbutton': 'QCheckBox',
        'TRadiobutton': 'QRadioButton',
        'TScale': 'QSlider',
        'TScrollbar': 'QScrollBar',
        'TProgressbar': 'QProgressBar',
        'TCombobox': 'QComboBox',
        'TNotebook': 'QTabWidget',
        'Treeview': 'QTreeWidget',
        'Horizontal.TProgressbar': 'QProgressBar::chunk { horizontal }',
        'Vertical.TProgressbar': 'QProgressBar::chunk { vertical }',
    }

    # Mapeo de métodos de gestión de grilla
    GRID_OPTION_MAPPING = {
        'row=': 'row,',
        'column=': 'column,',
        'rowspan=': 'rowSpan,',
        'columnspan=': 'columnSpan,',
        'sticky=': 'alignment,',
        'padx=': 'leftMargin, rightMargin,',
        'pady=': 'topMargin, bottomMargin,',
        'ipadx=': 'leftPadding, rightPadding,',
        'ipady=': 'topPadding, bottomPadding,',
    }

    # Mapeo de métodos de pack
    PACK_OPTION_MAPPING = {
        'side=': 'direction,',
        'fill=': 'sizePolicy,',
        'expand=': 'sizePolicy,',
        'anchor=': 'alignment,',
        'padx=': 'margins,',
        'pady=': 'margins,',
        'ipadx=': 'contentsMargins,',
        'ipady=': 'contentsMargins,',
    }

    # ===== FIN DE MAPEOS =====

    def __init__(self, input_path, output_path):
        super().__init__()
        self.input_path = input_path
        self.output_path = output_path
        self.conversion_stats = {
            'files_processed': 0,
            'widgets_converted': 0,
            'errors_found': 0
        }

    def run(self):
        try:
            if not os.path.exists(self.input_path):
                self.message.emit(f"Input path does not exist: {self.input_path}")
                self.finished.emit(self.conversion_stats)
                return
                
            if not os.path.exists(self.output_path):
                os.makedirs(self.output_path, exist_ok=True)
                self.message.emit(f"Created output directory: {self.output_path}")
            
            if os.path.isdir(self.input_path):
                self.convert_project()
            else:
                output_file = os.path.join(self.output_path, os.path.basename(self.input_path))
                self.convert_file(self.input_path, output_file)
                self.conversion_stats['files_processed'] = 1
                
            self.finished.emit(self.conversion_stats)
            
        except Exception as e:
            error_msg = f"Critical error in run method: {str(e)}"
            self.message.emit(error_msg)
            self.conversion_stats['errors_found'] += 1
            self.finished.emit(self.conversion_stats)

    def convert_project(self):
        try:
            for root, dirs, files in os.walk(self.input_path):
                for file in files:
                    if file.endswith('.py'):
                        input_file = os.path.join(root, file)
                        relative_path = os.path.relpath(root, self.input_path)
                        output_dir = os.path.join(self.output_path, relative_path)
                        os.makedirs(output_dir, exist_ok=True)
                        output_file = os.path.join(output_dir, file)
                        self.convert_file(input_file, output_file)
                        self.conversion_stats['files_processed'] += 1
                        self.progress.emit(self.conversion_stats['files_processed'])
        except Exception as e:
            self.message.emit(f"Error in convert_project: {str(e)}")
            raise

    def convert_file(self, input_file, output_file):
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            converted_content = self.convert_tkinter_to_pyside(content)
            
            # Contar widgets convertidos
            widgets_converted = 0
            if hasattr(self, 'WIDGET_MAPPING'):
                for old_widget in self.WIDGET_MAPPING:
                    if old_widget in content:
                        widgets_converted += content.count(old_widget)
            
            self.conversion_stats['widgets_converted'] += widgets_converted
            
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(converted_content)
                
            self.message.emit(f"Converted {input_file} -> {output_file} ({widgets_converted} widgets)")
                
        except Exception as e:
            self.conversion_stats['errors_found'] += 1
            error_msg = f"Error converting {input_file}: {str(e)}"
            self.message.emit(error_msg)

    def convert_tkinter_to_pyside(self, content):
        try:
            # Primero manejar imports para que las conversiones posteriores funcionen
            content = self.manage_imports(content)
            
            # Aplicar mapeo de widgets
            if hasattr(self, 'WIDGET_MAPPING'):
                for old, new in self.WIDGET_MAPPING.items():
                    # Manejar tanto tk.Widget como Widget solo
                    patterns = [
                        rf'\b{old}\b',  # Widget
                        rf'\btk\.{old}\b',  # tk.Widget
                        rf'\btkinter\.{old}\b',  # tkinter.Widget
                    ]
                    
                    for pattern in patterns:
                        if re.search(pattern, content):
                            content = re.sub(pattern, new, content)
            
            # Aplicar mapeo de métodos
            if hasattr(self, 'METHOD_MAPPING'):
                for old, new in self.METHOD_MAPPING.items():
                    content = content.replace(old, new)
            
            # Aplicar mapeo de propiedades
            if hasattr(self, 'PROPERTY_MAPPING'):
                for old, new in self.PROPERTY_MAPPING.items():
                    content = content.replace(old, new)
            
            # Convertir variables Tkinter
            content = self.convert_tk_variables(content)
            
            # Conversiones específicas adicionales
            content = self.convert_specific_patterns(content)
            
            return content
            
        except Exception as e:
            self.message.emit(f"Error in convert_tkinter_to_pyside: {str(e)}")
            return f"# Error during conversion: {str(e)}\n\n{content}"

    def convert_tk_variables(self, content):
        """Convierte variables Tkinter (StringVar, IntVar, etc.)"""
        if not hasattr(self, 'VARIABLE_MAPPING'):
            return content
            
        try:
            # Patrones para diferentes formas de usar variables Tkinter
            patterns = [
                # tk.StringVar(), tkinter.StringVar()
                r'(\w+)\s*=\s*(tk|tkinter|Tkinter)\.(StringVar|IntVar|DoubleVar|BooleanVar|Variable)\s*\(\s*\)',
                # StringVar(), IntVar() (sin prefijo)
                r'(\w+)\s*=\s*(StringVar|IntVar|DoubleVar|BooleanVar|Variable)\s*\(\s*\)',
                # tk.StringVar(value=""), etc.
                r'(\w+)\s*=\s*(tk|tkinter|Tkinter)\.(StringVar|IntVar|DoubleVar|BooleanVar|Variable)\s*\(([^)]*)\)',
                # Uso en widgets: textvariable=tk.StringVar()
                r'(textvariable|variable)\s*=\s*(tk|tkinter|Tkinter)\.(StringVar|IntVar|DoubleVar|BooleanVar|Variable)',
            ]
            
            for pattern in patterns:
                matches = re.findall(pattern, content)
                for match in matches:
                    if len(match) >= 3:
                        if match[2] in self.VARIABLE_MAPPING:  # StringVar, IntVar, etc.
                            qt_type = self.VARIABLE_MAPPING[match[2]]
                            
                            # Determinar el prefijo usado (tk., tkinter., o ninguno)
                            prefix = match[1] if len(match) > 1 and match[1] in ['tk', 'tkinter', 'Tkinter'] else ''
                            
                            if prefix:
                                # Caso: tk.StringVar() -> QString()
                                old_expr = f"{prefix}.{match[2]}"
                                content = content.replace(old_expr, qt_type)
                            else:
                                # Caso: StringVar() -> QString()
                                content = content.replace(match[2], qt_type)
            
            return content
        except Exception as e:
            self.message.emit(f"Error in convert_tk_variables: {str(e)}")
            return content

    def manage_imports(self, content):
        """Gestiona los imports de Tkinter y los reemplaza por imports de PySide6"""
        try:
            # Patrones de importación de Tkinter
            import_patterns = [
                r'^import tkinter.*\n?',
                r'^from tkinter.*\n?',
                r'^import Tkinter.*\n?',
                r'^from Tkinter.*\n?',
                r'^import ttk.*\n?',
                r'^from ttk.*\n?',
            ]
            
            # Eliminar imports de Tkinter
            for pattern in import_patterns:
                content = re.sub(pattern, '', content, flags=re.MULTILINE)
            
            # Verificar si ya hay imports de PySide6
            has_pyside_imports = any(
                re.search(pattern, content) 
                for pattern in [
                    r'from PySide6\..*import',
                    r'import PySide6\..*',
                    r'from PySide6 import',
                    r'import PySide6'
                ]
            )
            
            # Añadir imports de PySide6 si no existen
            if not has_pyside_imports:
                pyside_imports = [
                    "from PySide6.QtWidgets import *",
                    "from PySide6.QtCore import *",
                    "from PySide6.QtGui import *",
                    ""
                ]
                # Insertar al principio del contenido
                lines = content.split('\n')
                # Encontrar donde insertar (después de shebang y encoding)
                insert_index = 0
                for i, line in enumerate(lines):
                    if line.startswith('#!'):  # Shebang
                        insert_index = i + 1
                    elif line.startswith('# -*- coding:'):  # Encoding
                        insert_index = i + 1
                    elif line.strip() and not line.startswith('#'):  # Primera línea no comentario
                        break
                
                lines[insert_index:insert_index] = pyside_imports
                content = '\n'.join(lines)
            
            return content
        except Exception as e:
            self.message.emit(f"Error in manage_imports: {str(e)}")
            return content

    def convert_specific_patterns(self, content):
        """Maneja patrones específicos que necesitan conversión especial"""
        try:
            # Convertir mainloop() a exec()
            content = content.replace('mainloop()', 'exec()')
            
            # Convertir geometry("300x200") a setGeometry(0, 0, 300, 200)
            geometry_pattern = r'\.geometry\s*\(\s*["\'](\d+)x(\d+)["\']\s*\)'
            geometry_matches = re.findall(geometry_pattern, content)
            for width, height in geometry_matches:
                old_geometry = f'geometry("{width}x{height}")'
                new_geometry = f'setGeometry(0, 0, {width}, {height})'
                content = content.replace(old_geometry, new_geometry)
            
            # Convertir config() y configure()
            content = content.replace('.config(', '.setStyleSheet(')
            content = content.replace('.configure(', '.setStyleSheet(')
            
            # Convertir command= a clicked.connect()
            command_pattern = r'command\s*=\s*([^,\n\)]+)'
            command_matches = re.findall(command_pattern, content)
            for command in command_matches:
                content = content.replace(f'command={command}', f'clicked.connect({command})')
            
            return content
        except Exception as e:
            self.message.emit(f"Error in convert_specific_patterns: {str(e)}")
            return content

    def parse_options(self, options_str):
        """Parsea una cadena de opciones en un diccionario"""
        options_dict = {}
        if not options_str.strip():
            return options_dict
            
        try:
            options = re.split(r',\s*(?=(?:[^"]*"[^"]*")*[^"]*$)', options_str)
            
            for opt in options:
                if '=' in opt:
                    key, value = opt.split('=', 1)
                    key = key.strip()
                    value = value.strip()
                    
                    if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
                        value = value[1:-1]
                    
                    options_dict[key] = value
            
            return options_dict
        except Exception as e:
            self.message.emit(f"Error in parse_options: {str(e)}")
            return {}


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tkinter to PySide6 Converter")
        self.setGeometry(100, 100, 1200, 800)
        
        self.input_path = ""
        self.output_path = ""
        self.conversion_stats = {
            'files_processed': 0,
            'widgets_converted': 0,
            'errors_found': 0
        }
        
        self.init_ui()
        self.test_conversion()  # Prueba automática al iniciar
    
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        
        tabs = QTabWidget()
        layout.addWidget(tabs)
        
        conversion_tab = QWidget()
        conversion_layout = QVBoxLayout(conversion_tab)
        
        file_selection_layout = QHBoxLayout()
        
        self.input_label = QLabel("No file selected")
        file_selection_layout.addWidget(self.input_label)
        
        self.input_btn = QPushButton("Select Input File/Folder")
        self.input_btn.clicked.connect(self.select_input)
        file_selection_layout.addWidget(self.input_btn)
        
        self.output_btn = QPushButton("Select Output Folder")
        self.output_btn.clicked.connect(self.select_output)
        file_selection_layout.addWidget(self.output_btn)
        
        conversion_layout.addLayout(file_selection_layout)
        
        splitter = QSplitter(Qt.Horizontal)
        
        self.original_code = QTextEdit()
        self.original_code.setPlaceholderText("Original code will appear here")
        self.original_code_highlighter = TranslationHighlighter(self.original_code.document())
        
        self.converted_code = QTextEdit()
        self.converted_code.setPlaceholderText("Converted code will appear here")
        self.converted_code_highlighter = TranslationHighlighter(self.converted_code.document())
        
        splitter.addWidget(self.original_code)
        splitter.addWidget(self.converted_code)
        splitter.setSizes([600, 600])
        
        conversion_layout.addWidget(splitter)
        
        control_layout = QHBoxLayout()
        
        self.convert_btn = QPushButton("Convert")
        self.convert_btn.clicked.connect(self.start_conversion)
        control_layout.addWidget(self.convert_btn)
        
        self.progress_bar = QProgressBar()
        control_layout.addWidget(self.progress_bar)
        
        conversion_layout.addLayout(control_layout)
        
        tabs.addTab(conversion_tab, "Conversion")
        
        mapping_tab = QWidget()
        mapping_layout = QVBoxLayout(mapping_tab)
        
        mapping_info = QLabel(
            "Esta herramienta convierte automáticamente componentes Tkinter a PySide6\n\n"
            "Selecciona un archivo o carpeta de entrada y una carpeta de salida,\n"
            "luego haz clic en Convert para iniciar la conversión."
        )
        mapping_info.setWordWrap(True)
        mapping_layout.addWidget(mapping_info)
        
        # tabs.addTab(mapping_tab, "Info")

        # Pestaña de información
        about_tab = AboutTab()
        tabs.addTab(about_tab, "Information")  
        
        self.worker = None
    
    def select_input(self):
        # Dialogo para seleccionar archivo o carpeta
        dialog = QFileDialog()
        dialog.setFileMode(QFileDialog.AnyFile)
        path, _ = dialog.getOpenFileName(
            self, "Select Python File or Folder", "", "Python Files (*.py);;All Files (*)"
        )
        if path:
            self.input_path = path
            self.input_label.setText(path)
            if path.endswith('.py'):
                self.load_file_content(path)
    
    def select_output(self):
        path = QFileDialog.getExistingDirectory(self, "Select Output Directory")
        if path:
            self.output_path = path
            self.statusBar().showMessage(f"Output directory: {path}")
    
    def load_file_content(self, path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            self.original_code.setPlainText(content)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not read file: {str(e)}")
    
    def start_conversion(self):
        if not self.input_path:
            QMessageBox.warning(self, "Warning", "Please select an input file or folder")
            return
        
        if not self.output_path:
            QMessageBox.warning(self, "Warning", "Please select an output folder")
            return
        
        # Resetear estadísticas
        self.conversion_stats = {
            'files_processed': 0,
            'widgets_converted': 0,
            'errors_found': 0
        }
        
        # Conversión de vista previa
        if self.original_code.toPlainText():
            try:
                converted = self.convert_code(self.original_code.toPlainText())
                self.converted_code.setPlainText(converted)
            except Exception as e:
                QMessageBox.warning(self, "Preview Error", f"Preview conversion failed: {str(e)}")
        
        # Conversión de archivos
        self.worker = TranslationWorker(self.input_path, self.output_path)
        self.worker.progress.connect(self.progress_bar.setValue)
        self.worker.message.connect(self.show_message)
        self.worker.finished.connect(self.conversion_finished)
        self.worker.start()
        
        self.convert_btn.setEnabled(False)
        self.statusBar().showMessage("Conversion started...")
    
    def convert_code(self, code):
        worker = TranslationWorker("", "")
        return worker.convert_tkinter_to_pyside(code)
    
    def show_message(self, message):
        self.statusBar().showMessage(message)
        print(f"LOG: {message}")  # También imprimir en consola
    
    def conversion_finished(self, stats):
        self.convert_btn.setEnabled(True)
        self.progress_bar.setValue(0)
        
        result_msg = (
            f"Conversion completed!\n\n"
            f"Files processed: {stats['files_processed']}\n"
            f"Widgets converted: {stats['widgets_converted']}\n"
            f"Errors found: {stats['errors_found']}"
        )
        
        self.statusBar().showMessage("Conversion finished")
        QMessageBox.information(self, "Conversion Complete", result_msg)
    
    def test_conversion(self):
        """Método para testing con código de ejemplo que incluye variables"""
        test_code = """import tkinter as tk
from tkinter import ttk

class MyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Test Application")
        self.root.geometry("400x300")
        
        # Variables Tkinter
        self.text_var = tk.StringVar()
        self.int_var = tk.IntVar()
        self.bool_var = tk.BooleanVar()
        
        self.create_widgets()
    
    def create_widgets(self):
        # Frame principal
        main_frame = tk.Frame(self.root, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Label con variable
        self.label = tk.Label(main_frame, textvariable=self.text_var, font=("Arial", 16))
        self.label.pack(pady=10)
        
        # Button
        self.button = tk.Button(main_frame, text="Click me", command=self.on_button_click)
        self.button.pack(pady=5)
        
        # Entry con variable
        self.entry = tk.Entry(main_frame, width=30, textvariable=self.text_var)
        self.entry.pack(pady=5)
        
        # Checkbutton con variable
        self.check = tk.Checkbutton(main_frame, text="Enable", variable=self.bool_var)
        self.check.pack(pady=5)
        
        # Radiobutton con variable
        self.radio1 = tk.Radiobutton(main_frame, text="Option 1", variable=self.int_var, value=1)
        self.radio2 = tk.Radiobutton(main_frame, text="Option 2", variable=self.int_var, value=2)
        self.radio1.pack(pady=2)
        self.radio2.pack(pady=2)
    
    def on_button_click(self):
        self.text_var.set("Button clicked!")
        print(f"Checkbox: {self.bool_var.get()}")
        print(f"Radio: {self.int_var.get()}")

if __name__ == "__main__":
    root = tk.Tk()
    app = MyApp(root)
    root.mainloop()
"""
        
        self.original_code.setPlainText(test_code)
        try:
            converted = self.convert_code(test_code)
            self.converted_code.setPlainText(converted)
            self.statusBar().showMessage("Test conversion completed successfully")
        except Exception as e:
            self.statusBar().showMessage(f"Test conversion failed: {e}")


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()