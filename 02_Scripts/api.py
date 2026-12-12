
# ============================================================
# EFT BDY0101 - MercaBox
# API REST con Flask y PyMongo
# Estudiante: Lucia Villalobos Ospina
# ============================================================

import os
from pathlib import Path
from dotenv import load_dotenv
from pymongo import MongoClient
from flask import Flask, jsonify

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

client = MongoClient(
    os.environ["MONGODB_URI"],
    serverSelectionTimeoutMS=10000
)

db = client["mercabox_analitica"]

app = Flask(__name__)


# Endpoint 1 - Indicadores del negocio

@app.route("/kpis", methods=["GET"])
def obtener_kpis():

    pipeline = [
        {
            "$group": {
                "_id": None,

                "ventas_totales": {
                    "$sum": {
                        "$cond": [
                            {"$eq": ["$estado", "Completado"]},
                            "$total",
                            0
                        ]
                    }
                },

                "ticket_promedio": {
                    "$avg": {
                        "$cond": [
                            {"$eq": ["$estado", "Completado"]},
                            "$total",
                            None
                        ]
                    }
                },

                "tasa_conversion": {
                    "$avg": "$completado"
                },

                "pedidos_clientes_nuevos": {
                    "$avg": "$cliente_nuevo"
                }
            }
        }
    ]

    resultado = next(
        db.pedidos_limpios.aggregate(pipeline),
        None
    )

    if resultado is None:
        return jsonify({
            "error": "No existen datos analiticos"
        }), 404

    return jsonify({
        "ventas_totales": round(
            resultado["ventas_totales"], 2
        ),
        "ticket_promedio": round(
            resultado["ticket_promedio"] or 0, 2
        ),
        "tasa_conversion": round(
            resultado["tasa_conversion"] * 100, 2
        ),
        "pedidos_clientes_nuevos": round(
            resultado["pedidos_clientes_nuevos"] * 100, 2
        )
    })


# Endpoint 2 - Top 5 productos por monto vendido

@app.route("/top-productos", methods=["GET"])
def obtener_top_productos():

    pipeline = [
        {
            "$group": {
                "_id": "$producto",
                "monto_vendido": {
                    "$sum": "$monto"
                }
            }
        },
        {
            "$sort": {
                "monto_vendido": -1,
                "_id": 1
            }
        },
        {
            "$limit": 5
        },
        {
            "$project": {
                "_id": 0,
                "producto": "$_id",
                "monto_vendido": 1
            }
        }
    ]

    resultados = list(
        db.detalle_ventas.aggregate(pipeline)
    )

    return jsonify(resultados)


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
