import sqlite3

DB_NAME = "inventario.db"

def conectar():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def inicializar_db():
    conn = conectar()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sku TEXT UNIQUE NOT NULL,
            nombre TEXT NOT NULL,
            categoria TEXT NOT NULL,
            stock_actual INTEGER NOT NULL,
            ventas_ultimos_30_dias INTEGER NOT NULL,
            costo_unitario REAL NOT NULL
        )
    """)
    # Insertar datos iniciales de prueba si está vacía
    cur.execute("SELECT COUNT(*) FROM productos")
    if cur.fetchone()[0] == 0:
        datos_demo = [
            ("HW-001", "SSD NVMe 500GB", "Almacenamiento", 8, 24, 38.0),
            ("HW-002", "Memoria RAM DDR4 8GB", "Memorias", 25, 15, 22.0),
            ("HW-003", "Pasta Térmica MX-4", "Refrigeración", 4, 18, 7.5),
            ("HW-004", "Fuente 600W 80 Plus", "Energía", 12, 6, 55.0),
            ("PER-01", "Mouse Óptico USB", "Periféricos", 3, 30, 6.0),
        ]
        cur.executemany("""
            INSERT INTO productos (sku, nombre, categoria, stock_actual, ventas_ultimos_30_dias, costo_unitario)
            VALUES (?, ?, ?, ?, ?, ?)
        """, datos_demo)
    conn.commit()
    conn.close()

def obtener_productos():
    conn = conectar()
    cur = conn.cursor()
    cur.execute("SELECT id, sku, nombre, categoria, stock_actual, ventas_ultimos_30_dias, costo_unitario FROM productos")
    filas = cur.fetchall()
    conn.close()
    return filas

def agregar_producto(sku, nombre, categoria, stock, ventas_30d, costo):
    conn = conectar()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO productos (sku, nombre, categoria, stock_actual, ventas_ultimos_30_dias, costo_unitario)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (sku, nombre, categoria, stock, ventas_30d, costo))
    conn.commit()
    conn.close()

def registrar_salida(producto_id, cantidad):
    conn = conectar()
    cur = conn.cursor()
    cur.execute("""
        UPDATE productos
        SET stock_actual = MAX(0, stock_actual - ?),
            ventas_ultimos_30_dias = ventas_ultimos_30_dias + ?
        WHERE id = ?
    """, (cantidad, cantidad, producto_id))
    conn.commit()
    conn.close()