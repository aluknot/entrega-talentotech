import sqlite3
import constants as C

DB_PATH = 'inventario.db'

def _ejecutar_modificacion(sql, params=()):
    """Ejecuta una consulta de modificación (INSERT, UPDATE, DELETE)."""
    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            conn.commit()
            return cursor
    except sqlite3.Error as e:
        print(f"Error de base de datos: {e}")

def _ejecutar_consulta(sql, params=()):
    """Ejecuta una consulta de selección (SELECT) y devuelve los resultados."""
    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(sql, params)
            return [dict(row) for row in cursor.fetchall()]
    except sqlite3.Error as e:
        print(f"Error de base de datos: {e}")
        return []

def crear_tabla():
    """Crea la tabla de productos si no existe."""
    sql = f"""
        CREATE TABLE IF NOT EXISTS {C.TBL_PRODUCTOS} (
            {C.COL_ID} INTEGER PRIMARY KEY AUTOINCREMENT,
            {C.COL_NOMBRE} TEXT NOT NULL,
            {C.COL_DESCRIPCION} TEXT,
            {C.COL_CANTIDAD} INTEGER NOT NULL,
            {C.COL_PRECIO} REAL NOT NULL,
            {C.COL_CATEGORIA} TEXT
        )
    """
    _ejecutar_modificacion(sql)

def agregar_producto(nombre, descripcion, cantidad, precio, categoria):
    """Agrega un nuevo producto a la base de datos y devuelve su ID."""
    sql = f"""
        INSERT INTO {C.TBL_PRODUCTOS} ({C.COL_NOMBRE}, {C.COL_DESCRIPCION}, {C.COL_CANTIDAD}, {C.COL_PRECIO}, {C.COL_CATEGORIA}) 
        VALUES (?, ?, ?, ?, ?)
    """
    cursor = _ejecutar_modificacion(sql, (nombre, descripcion, cantidad, precio, categoria))
    if cursor:
        return cursor.lastrowid
    return None

def obtener_productos():
    """Obtiene todos los productos de la base de datos."""
    sql = f"SELECT * FROM {C.TBL_PRODUCTOS} ORDER BY {C.COL_NOMBRE}"
    return _ejecutar_consulta(sql)

def obtener_producto_por_id(id_producto):
    """Obtiene un único producto por su ID."""
    sql = f"SELECT * FROM {C.TBL_PRODUCTOS} WHERE {C.COL_ID} = ?"
    resultado = _ejecutar_consulta(sql, (id_producto,))
    return resultado[0] if resultado else None

def actualizar_producto(id, nombre, descripcion, cantidad, precio, categoria):
    """Actualiza un producto existente en la base de datos."""
    sql = f"""
        UPDATE {C.TBL_PRODUCTOS}
        SET {C.COL_NOMBRE} = ?, {C.COL_DESCRIPCION} = ?, {C.COL_CANTIDAD} = ?, {C.COL_PRECIO} = ?, {C.COL_CATEGORIA} = ?
        WHERE {C.COL_ID} = ?
    """
    _ejecutar_modificacion(sql, (nombre, descripcion, cantidad, precio, categoria, id))

def eliminar_producto(id):
    """Elimina un producto de la base de datos."""
    sql = f"DELETE FROM {C.TBL_PRODUCTOS} WHERE {C.COL_ID} = ?"
    _ejecutar_modificacion(sql, (id,))

def buscar_productos(termino):
    """Busca productos por nombre o categoría."""
    sql = f"SELECT * FROM {C.TBL_PRODUCTOS} WHERE {C.COL_NOMBRE} LIKE ? OR {C.COL_CATEGORIA} LIKE ?"
    return _ejecutar_consulta(sql, (f'%{termino}%', f'%{termino}%'))

if __name__ == '__main__':
    crear_tabla()
    print("Tabla 'productos' creada exitosamente (si no existía).")
