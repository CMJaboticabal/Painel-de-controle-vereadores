import logging
import serial
import serial.tools.list_ports
import time
import threading

try:
    import config
except ImportError:  # pragma: no cover - config.py sempre existe no projeto
    config = None

logger = logging.getLogger("arduino")

# Valores vindos de config.py (com padrão seguro caso a chave não exista)
BAUDRATE = getattr(config, 'ARDUINO_BAUDRATE', 9600)
SERIAL_TIMEOUT = getattr(config, 'ARDUINO_TIMEOUT', 1.0)
# Caracteres enviados ao firmware. Mantidos exatamente como já eram no código
# (open='0', cut='1'); centralizados aqui para ficar fácil alinhar com o firmware.
CMD_OPEN_AUDIO = getattr(config, 'ARDUINO_CMD_OPEN_AUDIO', '0')
CMD_CUT_AUDIO = getattr(config, 'ARDUINO_CMD_CUT_AUDIO', '1')

# Vendor IDs USB comuns de placas Arduino e conversores serial (CH340, FTDI, CP210x)
KNOWN_USB_VIDS = {0x2341, 0x2A03, 0x1A86, 0x0403, 0x10C4}

class ArduinoController:
    """Controlador para comunicação Serial com Arduino"""
    
    def __init__(self):
        self.serial = None
        self.port = None
        self.is_connected = False
        self.on_connection_change = None # Callback function (bool, port_name)
        # RLock: send_command() chama connect()/disconnect() com o lock já adquirido
        self.lock = threading.RLock()
        
    def find_arduino(self):
        """Tenta encontrar a porta serial de um Arduino (ou conversor USB-serial)."""
        ports = list(serial.tools.list_ports.comports())

        # 1) Placas reconhecidas por nome ou Vendor ID
        for port in ports:
            desc = port.description or ""
            if "Arduino" in desc or "USB Serial" in desc or port.vid in KNOWN_USB_VIDS:
                return port.device

        # 2) Qualquer outra porta USB (ignora Bluetooth, console etc.)
        for port in ports:
            if port.vid is not None:
                return port.device

        return None

    def connect(self, port_name=None):
        """Conecta ao Arduino (Automaticamente ou em Porta Específica)"""
        with self.lock:
            if self.is_connected:
                return True
                
            port = port_name if port_name else self.find_arduino()
            
            if not port:
                logger.warning("Nenhum Arduino encontrado.")
                if self.on_connection_change:
                    self.on_connection_change(False, None)
                return False
                
            try:
                self.serial = serial.Serial(port, BAUDRATE, timeout=SERIAL_TIMEOUT)
                time.sleep(2) # Aguarda inicialização do Arduino (reset)
                
                self.port = port
                self.is_connected = True
                logger.info("Arduino conectado em %s", port)
                
                if self.on_connection_change:
                    self.on_connection_change(True, port)
                    
                return True
            except Exception as e:
                logger.error("Erro ao conectar Arduino em %s: %s", port, e)
                self.is_connected = False
                if self.on_connection_change:
                    self.on_connection_change(False, None)
                return False
    
    def keep_alive(self):
        """Mantém a conexão serial ativa (Envia pulso simples)"""
        # Envia um caractere vazio (newline) apenas para manter o link ativo
        # Isso evita que alguns arduinos entrem em idle ou que o watchdog do firmware desligue o relé
        try:
            with self.lock:
                if self.is_connected and self.serial:
                    self.serial.write(b'\n')
        except Exception:
            pass # Ignorar erros no keepalive para não spanar logs

    def disconnect(self):
        """Desconecta do Arduino"""
        with self.lock:
            if self.serial and self.serial.is_open:
                self.serial.close()
            
            self.serial = None
            self.is_connected = False
            self.port = None
            
            if self.on_connection_change:
                self.on_connection_change(False, None)

    def send_command(self, command):
        """Envia um comando para o Arduino"""
        with self.lock:
            if not self.is_connected or not self.serial:
                logger.warning("Comando '%s' sem conexão; tentando reconectar.", command)
                # Tenta reconectar automaticamente
                if not self.connect():
                    return False
            
            try:
                # Envia comando com quebra de linha
                cmd_str = f"{command}\n"
                self.serial.write(cmd_str.encode('utf-8'))
                logger.info("Comando enviado Arduino: %s", command)
                return True
            except Exception as e:
                logger.error("Erro ao enviar comando serial: %s", e)
                self.disconnect() # Assume desconexão em erro de escrita
                return False

    def open_audio(self):
        """
        Liberar áudio.
        Lógica Invertida para Relé NF (Normalmente Fechado):
        Envia '0' para DESLIGAR o relé, permitindo que o contato repouse em Fechado (Som ON).
        """
        return self.send_command(CMD_OPEN_AUDIO)

    def cut_audio(self):
        """
        Cortar áudio.
        Lógica Invertida para Relé NF (Normalmente Fechado):
        Envia '1' para LIGAR o relé, abrindo o contato NF (Som OFF).
        """
        return self.send_command(CMD_CUT_AUDIO)

    def check_connection(self):
        """Verifica se a porta ainda está acessível"""
        if not self.port:
            return False
        
        # Modo simples: tentar achar a porta na lista novamente
        ports = [p.device for p in serial.tools.list_ports.comports()]
        return self.port in ports

    def list_available_ports(self):
        """Retorna lista de portas COM disponíveis como dicionários"""
        return [{'device': p.device, 'description': p.description} for p in serial.tools.list_ports.comports()]
