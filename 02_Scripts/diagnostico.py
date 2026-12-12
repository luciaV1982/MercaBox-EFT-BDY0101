
# ============================================================
# EFT BDY0101 - MercaBox
# Diagnostico de calidad de datos
# ============================================================

import os
from pathlib import Path
from dotenv import load_dotenv
from pymongo import MongoClient
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

client = MongoClient(
    os.environ["MONGODB_URI"],
    serverSelectionTimeoutMS=10000
)

try:
    db = client["mercabox"]

    clientes = pd.DataFrame(list(db.clientes.find()))
    productos = pd.DataFrame(list(db.productos.find()))
    pedidos = pd.DataFrame(list(db.pedidos.find()))

    print("=" * 60)
    print("MERCABOX - DIAGNOSTICO DE CALIDAD DE DATOS")
    print("=" * 60)

    print("\nDATOS ORIGINALES")
    print("Clientes:", len(clientes))
    print("Productos:", len(productos))
    print("Pedidos:", len(pedidos))

    print("\nT1 - PEDIDOS DUPLICADOS")

    duplicados = pedidos.duplicated(
        subset=["cliente_id", "fecha"]
    ).sum()

    print("Pedidos originales:", len(pedidos))
    print("Duplicados:", duplicados)
    print("Pedidos unicos esperados:", len(pedidos) - duplicados)

    print("\nT2 - REGIONES")

    print("Variantes originales:", clientes["region"].nunique())

    regiones = clientes["region"].str.strip().str.title()

    print("Regiones normalizadas:", regiones.nunique())

    for region in sorted(regiones.unique()):
        print("-", region)

    print("\nT3 - PRECIOS UNITARIOS")

    items = [
        item
        for pedido in pedidos["items"]
        for item in pedido
    ]

    precios_texto = sum(
        isinstance(item["precio_unitario"], str)
        for item in items
    )

    print("Total items originales:", len(items))
    print("Precios almacenados como texto:", precios_texto)

    print("\nT4 - FECHAS")

    fechas_texto = pedidos["fecha"].map(
        lambda valor: isinstance(valor, str)
    ).sum()

    print("Fechas almacenadas como texto:", fechas_texto)

    print("\nESTADOS DE PEDIDOS")

    print(pedidos["estado"].value_counts().to_string())

    print("\nDiagnostico finalizado correctamente.")
    print("No se modificaron los datos originales.")

finally:
    client.close()
