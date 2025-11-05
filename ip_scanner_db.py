import subprocess
import mysql.connector
from datetime import datetime
import os

# ----------------------------------------------------------------------
#                         CONFIGURACIÓN MYSQL
# ----------------------------------------------------------------------
MYSQL_CONFIG = {
    'user': 'root',                  # <<< REEMPLAZA con tu usuario (ej: 'root')
    'password': '031404',                  # <<< REEMPLAZA con tu contraseña (ej: '')
    'host': '127.0.0.1',             # localhost
    'database': 'ip_scanner_db'      # Base de datos que creaste
}

# ----------------------------------------------------------------------
#                       CONFIGURACIÓN DE ESCANEO
# ----------------------------------------------------------------------
# Define la subred y el rango a escanear. 
SUBNET = "192.168.1."
START_RANGE = 1
END_RANGE = 20 # Solo 20 IPs para la prueba. Puedes cambiarlo a 254 si quieres escanear toda la red.
PING_COUNT = 1 
TIMEOUT_MS = 500

def get_mysql_connection():
    """Establece y retorna la conexión a MySQL."""
    try:
        conn = mysql.connector.connect(**MYSQL_CONFIG)
        return conn
    except mysql.connector.Error as err:
        print(f"Error al conectar con MySQL: {err}")
        print("Asegúrate de que MySQL esté corriendo y las credenciales sean correctas.")
        return None

def scan_ip(ip_address):
    """Ejecuta el ping y retorna True si el TTL indica que está activa."""
    
    # Determina el comando de ping según el sistema operativo
    if os.name == 'nt':
        # Windows: -n (count), -w (timeout en ms)
        command = ['ping', '-n', str(PING_COUNT), '-w', str(TIMEOUT_MS), ip_address]
    else:
        # Linux/macOS: -c (count), -W (timeout en segundos)
        command = ['ping', '-c', str(PING_COUNT), '-W', '0.5', ip_address]

    try:
        # Ejecutar el comando y capturar la salida
        result = subprocess.run(command, capture_output=True, text=True, timeout=1)
        output = result.stdout.lower()

        # La clave para detectar una IP activa es buscar la respuesta con "ttl="
        # Esto cumple el requisito de "buscar dentro las que tengan ttl"
        if result.returncode == 0 and ("ttl=" in output or "ttl=" in result.stderr.lower()):
            return True
        else:
            return False

    except subprocess.TimeoutExpired:
        return False
    except Exception as e:
        print(f"Error al hacer ping a {ip_address}: {e}")
        return False


def main_scan_and_save():
    """Función principal: Escanea las IPs y guarda los datos en MySQL."""
    conn = get_mysql_connection()
    if conn is None:
        return

    cursor = conn.cursor()
    scan_time = datetime.now()
    active_count = 0
    
    print("-" * 50)
    print(f"Iniciando escaneo de {SUBNET} de .{START_RANGE} a .{END_RANGE}...")
    
    # 1. Eliminar datos anteriores para mantener la tabla limpia con solo el último escaneo
    try:
        cursor.execute("DELETE FROM network_scan")
        conn.commit()
    except mysql.connector.Error as err:
        print(f"Advertencia: No se pudo limpiar la tabla. Error: {err}")
    

    # 2. Iterar sobre el rango de IPs
    for i in range(START_RANGE, END_RANGE + 1):
        ip = SUBNET + str(i)
        
        is_active = scan_ip(ip)
        status_text = "Activa" if is_active else "Inactiva"
        
        if is_active:
            active_count += 1

        print(f"-> Escaneado {ip}: {status_text}")
        
        # 3. Preparar e insertar la sentencia SQL (incluyendo fecha y hora)
        sql = "INSERT INTO network_scan (ip_address, status, scan_timestamp) VALUES (%s, %s, %s)"
        val = (ip, status_text, scan_time)
        
        try:
            cursor.execute(sql, val)
        except mysql.connector.Error as err:
            print(f"Error al insertar {ip}: {err}")
            
    # 4. Confirmar los cambios y cerrar la conexión
    conn.commit()
    cursor.close()
    conn.close()

    print("-" * 50)
    print(f"Escaneo finalizado a las {scan_time.strftime('%H:%M:%S')}. IPs activas: {active_count}")
    print("Datos guardados exitosamente en MySQL.")
    print("-" * 50)

if __name__ == "__main__":
    main_scan_and_save()