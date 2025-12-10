from src.database.connection import get_db_connection

def create_tables():
    """Crea las tablas necesarias en la base de datos si no existen."""
    schema = """
    CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        telefono TEXT,
        direccion TEXT,
        fecha_registro DATE DEFAULT (DATE('now'))
    );

    CREATE TABLE IF NOT EXISTS lotes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        proveedor TEXT NOT NULL,
        peso_total REAL NOT NULL,
        peso_disponible REAL NOT NULL,
        costo_total REAL NOT NULL,
        costo_por_kg REAL NOT NULL,
        fecha_compra DATE DEFAULT (DATE('now')),
        estado TEXT DEFAULT 'ACTIVO' CHECK(estado IN ('ACTIVO', 'AGOTADO'))
    );

    CREATE TABLE IF NOT EXISTS ventas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id INTEGER,
        nombre_cliente_directo TEXT,
        lote_id INTEGER NOT NULL,
        tipo_producto TEXT NOT NULL,
        peso_vendido REAL NOT NULL,
        precio_por_kg REAL NOT NULL,
        total REAL NOT NULL,
        fecha_venta DATETIME DEFAULT (DATETIME('now', 'localtime')),
        numero_factura TEXT,
        FOREIGN KEY(cliente_id) REFERENCES clientes(id),
        FOREIGN KEY(lote_id) REFERENCES lotes(id)
    );

    CREATE TABLE IF NOT EXISTS facturas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        numero TEXT NOT NULL,
        fecha DATETIME DEFAULT (DATETIME('now', 'localtime')),
        total REAL NOT NULL,
        pdf_path TEXT
    );
    """
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # --- MIGRACIÓN AUTOMÁTICA (Detectar esquema antiguo) ---
        try:
            cursor.execute("PRAGMA table_info(facturas)")
            columns = [info[1] for info in cursor.fetchall()]
            if 'venta_id' in columns:
                print("Detectado esquema antiguo en tabla 'facturas'. Migrando...")
                cursor.execute("DROP TABLE facturas")
                print("Tabla 'facturas' antigua eliminada.")
        except Exception as e:
            print(f"Nota: Error verificando esquema: {e}")
            
        # --- CREACIÓN DE TABLAS ---
        conn.executescript(schema)
        print("Tablas verificadas y creadas exitosamente.")

if __name__ == "__main__":
    create_tables()
