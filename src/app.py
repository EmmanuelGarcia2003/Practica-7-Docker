import os
import time
from flask import Flask
import mysql.connector
from mysql.connector import Error

# --- Configuración de la Base de Datos (variables de entorno) ---
DB_HOST = os.environ.get('MYSQL_HOST', 'db')
DB_USER = os.environ.get('MYSQL_USER', 'user')
DB_PASS = os.environ.get('MYSQL_PASSWORD', 'password')
DB_NAME = os.environ.get('MYSQL_DATABASE', 'appdb')

app = Flask(__name__)

# Función para intentar la conexión con reintentos.
def get_db_connection():
    max_retries = 5
    retry_delay = 5
    for i in range(max_retries):
        try:
            conn = mysql.connector.connect(
                host=DB_HOST, user=DB_USER, password=DB_PASS, database=DB_NAME
            )
            print("Conexión a MySQL exitosa.")
            return conn
        except Error as e:
            print(f"Intento {i+1} de conexión fallido: {e}")
            if i < max_retries - 1:
                time.sleep(retry_delay)
            else:
                print("No se pudo conectar a la base de datos después de varios intentos.")
                raise

# Inicialización: crea la tabla 'visits' si no existe.
def initialize_db(conn):
    try:
        cursor = conn.cursor()
        cursor.execute("CREATE TABLE IF NOT EXISTS visits (id INT AUTO_INCREMENT PRIMARY KEY, count INT NOT NULL DEFAULT 0, last_visit TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP)")
        cursor.execute("SELECT count FROM visits WHERE id = 1")
        if cursor.fetchone() is None:
            cursor.execute("INSERT INTO visits (id, count) VALUES (1, 0)")
            conn.commit()
        cursor.close()
    except Error as e:
        print(f"Error al inicializar la base de datos: {e}")

@app.route('/')
def hello_world():
    conn = None
    try:
        conn = get_db_connection()
        initialize_db(conn)
        cursor = conn.cursor()

        # Incrementar y leer el contador
        cursor.execute("UPDATE visits SET count = count + 1 WHERE id = 1")
        conn.commit()
        cursor.execute("SELECT count FROM visits WHERE id = 1")
        visit_count = cursor.fetchone()[0]
        cursor.close()

        # Respuesta HTML
        message = f"""
        <div style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
            <h1 style="color: #38a169;">¡Hola Mundo! (Python/Flask)</h1>
            <p style="font-size: 1.2em;">Conexión a MySQL Exitosa (Contador Persistente).</p>
            <hr style="width: 300px; margin: 20px auto;">
            <p style="font-size: 1.5em; font-weight: bold;">Has visitado esta página: <span style="color: #dd6b20;">{visit_count}</span> veces.</p>
        </div>
        """
        return message

    except Exception as e:
        return f"""<h1 style="color: #e53e3e;">Error de Conexión a la Base de Datos: {e}</h1>"""
    finally:
        if conn and conn.is_connected():
            conn.close()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)