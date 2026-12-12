
# ============================================================
# EFT BDY0101 - MercaBox
# Operaciones CRUD con PyMongo
# Estudiante: Lucia Villalobos Ospina
# ============================================================

import os
from pathlib import Path
from pprint import pprint
from datetime import datetime
from uuid import uuid4
from dotenv import load_dotenv
from pymongo import MongoClient

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

client = MongoClient(
    os.environ["MONGODB_URI"],
    serverSelectionTimeoutMS=10000
)

db = client["mercabox"]

cliente_id = f"cli_prueba_{uuid4().hex[:8]}"
producto_id = "prod_1"

precio_original = None
precio_nuevo = None
precio_modificado = False


def encabezado(titulo):
    print("\n" + "=" * 65)
    print(titulo)
    print("=" * 65)


try:
    # CREATE - Crear un cliente nuevo

    encabezado("CREATE - Crear cliente")

    nuevo_cliente = {
        "_id": cliente_id,
        "nombre": "Cliente Prueba EFT",
        "email": "prueba@mercabox.example",
        "region": "Metropolitana",
        "fecha_registro": datetime.now().isoformat(
            timespec="seconds"
        )
    }

    resultado = db.clientes.insert_one(nuevo_cliente)

    print("Cliente creado:", resultado.inserted_id)
    print("Operacion CREATE: OK")

    # READ - Consultar el cliente creado

    encabezado("READ - Consultar cliente")

    cliente = db.clientes.find_one({
        "_id": cliente_id
    })

    assert cliente is not None, "Cliente no encontrado"

    pprint(cliente, sort_dicts=False)
    print("Operacion READ: OK")

    # UPDATE - Actualizar el precio de un producto

    encabezado("UPDATE - Actualizar precio de producto")

    producto = db.productos.find_one({
        "_id": producto_id
    })

    assert producto is not None, "Producto no encontrado"

    precio_original = producto["precio"]
    precio_nuevo = precio_original + 1000

    print("Producto:", producto["nombre"])
    print("Precio original:", precio_original)

    resultado = db.productos.update_one(
        {"_id": producto_id, "precio": precio_original},
        {"$set": {"precio": precio_nuevo}}
    )

    precio_modificado = resultado.modified_count == 1

    assert precio_modificado, "Precio no actualizado"

    producto_actualizado = db.productos.find_one({
        "_id": producto_id
    })

    print("Precio actualizado:", producto_actualizado["precio"])
    print("Documentos modificados:", resultado.modified_count)

    assert producto_actualizado["precio"] == precio_nuevo

    print("Operacion UPDATE: OK")

    # DELETE - Eliminar el cliente de prueba

    encabezado("DELETE - Eliminar cliente")

    resultado = db.clientes.delete_one({
        "_id": cliente_id
    })

    print("Documentos eliminados:", resultado.deleted_count)

    assert resultado.deleted_count == 1
    assert db.clientes.find_one({"_id": cliente_id}) is None

    print("Cliente eliminado correctamente")
    print("Operacion DELETE: OK")

finally:
    try:
        # Restaurar datos originales despues de la prueba

        encabezado("LIMPIEZA Y VALIDACION FINAL")

        if precio_modificado:
            restauracion = db.productos.update_one(
                {
                    "_id": producto_id,
                    "precio": precio_nuevo
                },
                {"$set": {"precio": precio_original}}
            )

            print(
                "Precio restaurado:",
                restauracion.modified_count == 1
            )

        # Eliminar el cliente de prueba si quedo pendiente
        db.clientes.delete_one({"_id": cliente_id})

        print("Total clientes:", db.clientes.count_documents({}))
        print("Total productos:", db.productos.count_documents({}))
        print("Total pedidos:", db.pedidos.count_documents({}))

    finally:
        client.close()
