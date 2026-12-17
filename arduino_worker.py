"""Thread Qt para conectar ao Arduino sem travar a interface."""

from PySide6.QtCore import QThread, Signal


class ArduinoConnectionThread(QThread):
    """Thread para conectar ao Arduino sem travar a GUI"""
    finished = Signal(bool)
    
    def __init__(self, arduino_controller, preferred_port=None):
        super().__init__()
        self.arduino = arduino_controller
        self.preferred_port = preferred_port
        
    def run(self):
        connected = False
        # Tentar porta preferida primeiro
        if self.preferred_port:
             print(f"DEBUG: Tentando conectar Arduino na porta salva: {self.preferred_port}")
             connected = self.arduino.connect(self.preferred_port)
        
        # Se falhou ou não tinha preferida, auto-discovery
        if not connected:
            if self.preferred_port:
                print("DEBUG: Conexão na porta salva falhou. Tentando auto-conexão...")
            connected = self.arduino.connect()
            
        self.finished.emit(connected)
