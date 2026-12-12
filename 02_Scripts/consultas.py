
# ============================================================
# EFT BDY0101 - MercaBox
# Consultas MongoDB con PyMongo
# Estudiante: Lucia Villalobos Ospina
# ============================================================

import os
from pathlib import Path
from pprint import pprint
from dotenv import load_dotenv
from pymongo import MongoClient

# Configuracion de la conexion segura
ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

client = MongoClient(
    os.environ["MONGODB_URI"],
    serverSelectionTimeoutMS=10000
)

db = client["mercabox"]


def mostrar(titulo, resultados):
    print("\n" + "=" * 65)
    print(titulo)
    print("=" * 65)

    for resultado in resultados:
        pprint(resultado, sort_dicts=False)


try:
    # Q1 - Filtro y proyeccion
    # Pedidos completados de un cliente

    q1 = db.pedidos.find(
        {
            "cliente_id": "cli_169",
            "estado": "Completado"
        },
        {
            "_id": 0,
            "fecha": 1,
            "estado": 1
        }
    ).sort("fecha", 1)

    mostrar(
        "Q1 - Pedidos completados del cliente cli_169",
        q1
    )

    # Q2 - Unwind y agrupacion
    # Top 5 productos por unidades vendidas

    q2 = db.pedidos.aggregate([
        {"$match": {"estado": "Completado"}},
        {"$unwind": "$items"},
        {"$group": {
            "_id": "$items.producto_id",
            "unidades_vendidas": {
                "$sum": "$items.cantidad"
            }
        }},
        {"$sort": {"unidades_vendidas": -1, "_id": 1}},
        {"$limit": 5},
        {"$lookup": {
            "from": "productos",
            "localField": "_id",
            "foreignField": "_id",
            "as": "producto"
        }},
        {"$unwind": "$producto"},
        {"$project": {
            "_id": 0,
            "producto_id": "$_id",
            "producto": "$producto.nombre",
            "unidades_vendidas": 1
        }}
    ])

    mostrar(
        "Q2 - Top 5 productos por unidades vendidas",
        q2
    )

    # Q3 - Agrupacion de ventas por mes
    # Conversion del precio unitario a numero

    q3 = db.pedidos.aggregate([
        {"$match": {"estado": "Completado"}},
        {"$unwind": "$items"},
        {"$group": {
            "_id": {"$substrBytes": ["$fecha", 0, 7]},
            "total_vendido": {
                "$sum": {
                    "$multiply": [
                        "$items.cantidad",
                        {"$toDouble": "$items.precio_unitario"}
                    ]
                }
            }
        }},
        {"$sort": {"_id": 1}},
        {"$project": {
            "_id": 0,
            "mes": "$_id",
            "total_vendido": 1
        }}
    ])

    mostrar("Q3 - Total vendido por mes (CLP)", q3)

    # Q4 - Lookup entre pedidos y clientes
    # Cantidad de pedidos por region

    q4 = db.pedidos.aggregate([
        {"$lookup": {
            "from": "clientes",
            "localField": "cliente_id",
            "foreignField": "_id",
            "as": "cliente"
        }},
        {"$unwind": "$cliente"},
        {"$group": {
            "_id": "$cliente.region",
            "cantidad_pedidos": {"$sum": 1}
        }},
        {"$sort": {"cantidad_pedidos": -1, "_id": 1}},
        {"$project": {
            "_id": 0,
            "region": "$_id",
            "cantidad_pedidos": 1
        }}
    ])

    mostrar("Q4 - Cantidad de pedidos por region", q4)

    print("\nConsultas Q1 a Q4 ejecutadas correctamente.")

finally:
    client.close()
