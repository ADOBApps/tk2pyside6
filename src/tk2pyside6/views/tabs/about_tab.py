from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                               QHBoxLayout, QGroupBox, QLabel, QSlider, QDoubleSpinBox,
                               QTabWidget, QPushButton, QSizePolicy, QTextEdit, 
                               QFrame, QScrollArea, QGridLayout)


class AboutTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        scroll_layout = QVBoxLayout(content)
        
        # Developer information
        dev_group = QGroupBox("Información del Desarrollador")
        dev_layout = QVBoxLayout()
        
        dev_info = QLabel()
        dev_info.setText("""
        <p><b>Developer:</b> Acxel David Orozco Baldomero</p>
        <p><b>Date:</b> 13/09/2025</p>
        <p><b>Contact:</b> acxel.orozco@correounivalle.edu.co.com</p>
        <p><b>GitHub:</b> <a href="https://github.com/ADOBApps">github.com/ADOBApps</a></p>
        <hr>
        <h3>Tecnologías Utilizadas</h3>
        <ul>
            <li>Python 3.x</li>
            <li>PySide6 para la interfaz gráfica</li>
            <li>Expresiones regulares para análisis de código</li>
            <li>Briefcase para empaquetado multiplataforma</li>
        </ul>
                         
        <h3>Características del Conversor Tkinter a PySide6</h3>
        <ul>
            <li>Conversión automática de widgets Tkinter a PySide6</li>
            <li>Soporte para variables Tkinter (StringVar, IntVar, BooleanVar)</li>
            <li>Conversión de métodos y propiedades</li>
            <li>Manejo de imports automático</li>
            <li>Conversión de geometría (pack, grid, place)</li>
            <li>Conversión de eventos y señales</li>
            <li>Soporte para proyectos completos y archivos individuales</li>
            <li>Interfaz visual con resaltado de sintaxis</li>
            <li>Vista previa en tiempo real</li>
        </ul>
        
        <h3>Instrucciones de Uso</h3>
        <ol>
            <li>Selecciona un archivo .py individual o una carpeta con el botón "Select Input File/Folder"</li>
            <li>Selecciona una carpeta de destino con el botón "Select Output Folder"</li>
            <li>Haz clic en "Convert" para iniciar la conversión</li>
            <li>Observa la vista previa del código convertido en el panel derecho</li>
            <li>Revisa los mensajes de estado en la barra inferior</li>
            <li>Los archivos convertidos se guardarán en la carpeta de destino</li>
        </ol>
        
        <h3>Limitaciones y Consideraciones</h3>
        <ul>
            <li>La conversión automática puede requerir ajustes manuales</li>
            <li>Algunos patrones complejos de Tkinter pueden no convertirse perfectamente</li>
            <li>Los layouts (pack, grid, place) se convierten a setGeometry()</li>
            <li>Es posible que necesites ajustar manualmente el manejo de eventos</li>
            <li>Revisa siempre el código convertido antes de usarlo en producción</li>
        </ul>
        
        <h3>Widgets Soportados</h3>
        <ul>
            <li>Tk → QMainWindow</li>
            <li>Label → QLabel</li>
            <li>Button → QPushButton</li>
            <li>Entry → QLineEdit</li>
            <li>Frame → QFrame</li>
            <li>Canvas → QGraphicsView</li>
            <li>Text → QTextEdit</li>
            <li>Listbox → QListWidget</li>
            <li>Scrollbar → QScrollBar</li>
            <li>Y muchos más...</li>
        </ul>
        
        <h3>Métodos de Conversión</h3>
        <ul>
            <li>pack(), grid(), place() → setGeometry()</li>
            <li>config(), configure() → setStyleSheet()</li>
            <li>get() → text()</li>
            <li>set() → setText()</li>
            <li>bind() → connect()</li>
            <li>mainloop() → exec()</li>
        </ul>
        
        <h3>Para Desarrolladores</h3>
        <p>Esta herramienta es ideal para migrar aplicaciones legacy de Tkinter a PySide6, 
        aprovechando las ventajas de Qt como mejor rendimiento, widgets más modernos 
        y mejor soporte multiplataforma.</p>
        
        <p style="font-style: italic;">Desarrollado con fines educativos y de productividad - Septiembre 2025</p>
        """)
        dev_info.setWordWrap(True)
        dev_info.setOpenExternalLinks(True)
        dev_layout.addWidget(dev_info)
        dev_group.setLayout(dev_layout)
        scroll_layout.addWidget(dev_group)
        
        # Tips and best practices group
        tips_group = QGroupBox("Consejos y Mejores Prácticas")
        tips_layout = QVBoxLayout()
        
        tips_info = QLabel()
        tips_info.setText("""
        <h3>Después de la Conversión</h3>
        <ul>
            <li><b>Revisa manualmente</b> el código convertido</li>
            <li><b>Ajusta los layouts</b> - considera usar QVBoxLayout/QHBoxLayout en lugar de setGeometry</li>
            <li><b>Verifica los eventos</b> - algunos eventos pueden necesitar ajustes manuales</li>
            <li><b>Prueba exhaustivamente</b> la aplicación convertida</li>
            <li><b>Optimiza los estilos</b> - usa QSS (Qt Style Sheets) para un mejor aspecto</li>
        </ul>
        
        <h3>Ventajas de PySide6 sobre Tkinter</h3>
        <ul>
            <li>Interfaz más moderna y profesional</li>
            <li>Mejor rendimiento y responsiveness</li>
            <li>Soporte nativo para High DPI displays</li>
            <li>Widgets más avanzados y personalizables</li>
            <li>Mejor documentación y comunidad activa</li>
            <li>Soporte multiplataforma consistente</li>
            <li>Integración con herramientas modernas</li>
        </ul>
        
        <h3>Soporte y Contribuciones</h3>
        <p>Si encuentras algún problema o tienes sugerencias para mejorar esta herramienta, 
        no dudes en contactarme o contribuir al proyecto en GitHub.</p>
        
        <p><b>Nota:</b> Esta herramienta es un work in progress. Algunas conversiones 
        pueden requerir ajustes manuales para funcionar correctamente.</p>
        """)
        tips_info.setWordWrap(True)
        tips_layout.addWidget(tips_info)
        tips_group.setLayout(tips_layout)
        scroll_layout.addWidget(tips_group)
        
        scroll.setWidget(content)
        layout.addWidget(scroll)