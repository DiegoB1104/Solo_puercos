from src.database.connection import get_db_connection

def create_tables():
    """Crea las tablas necesarias en la base de datos si no existen."""
    schema = """
    CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        telefono TEXT,
        fecha_registro DATE DEFAULT (DATE('now'))
    );

    CREATE TABLE IF NOT EXISTS lotes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        proveedor TEXT NOT NULL,
        peso_total REAL NOT NULL,
        peso_disponible REAL NOT NULL,
        cantidad_cerdos INTEGER NOT NULL,
        costo_total REAL NOT NULL,
        costo_por_kg REAL NOT NULL,
        fecha_compra DATE DEFAULT (DATE('now')),
        estado TEXT DEFAULT 'ACTIVO' CHECK(estado IN ('ACTIVO', 'AGOTADO'))
    );

    CREATE TABLE IF NOT EXISTS cerdos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        lote_id INTEGER NOT NULL,
        peso REAL NOT NULL,
        estado TEXT DEFAULT 'VIVO' CHECK(estado IN ('VIVO', 'SACRIFICADO')),
        FOREIGN KEY(lote_id) REFERENCES lotes(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS ventas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id INTEGER,
        nombre_cliente_directo TEXT,
        tipo_producto TEXT NOT NULL,
        peso_vendido REAL NOT NULL,
        precio_por_kg REAL NOT NULL,
        total REAL NOT NULL,
        fecha_venta DATETIME DEFAULT (DATETIME('now', 'localtime')),
        numero_factura TEXT,
        estado_pago TEXT DEFAULT 'PAGADO',  -- 'PAGADO', 'PENDIENTE'
        monto_pagado REAL DEFAULT 0,
        monto_pendiente REAL DEFAULT 0,
        FOREIGN KEY(cliente_id) REFERENCES clientes(id)
    );

    CREATE TABLE IF NOT EXISTS pagos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        venta_id INTEGER NOT NULL,
        monto REAL NOT NULL,
        fecha DATETIME DEFAULT (DATETIME('now', 'localtime')),
        FOREIGN KEY(venta_id) REFERENCES ventas(id)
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
        conn.executescript(schema)
        print("Tablas verificadas y creadas exitosamente.")

if __name__ == "__main__":
    create_tables()
