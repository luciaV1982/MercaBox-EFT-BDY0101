
# ============================================================
# EFT BDY0101 - MercaBox
# Proceso ETL con PyMongo y Pandas
# Estudiante: Lucia Villalobos Ospina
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

origen = client["mercabox"]
destino = client["mercabox_analitica"]


def encabezado(titulo):
    print("\n" + "=" * 65)
    print(titulo)
    print("=" * 65)


def validar(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


try:
    # ========================================================
    # EXTRACT - Extraccion desde MongoDB Atlas
    # ========================================================

    encabezado("EXTRACT - Datos originales")

    clientes = pd.DataFrame(list(origen.clientes.find()))
    productos = pd.DataFrame(list(origen.productos.find()))
    pedidos = pd.DataFrame(list(origen.pedidos.find()))

    print("Clientes:", len(clientes))
    print("Productos:", len(productos))
    print("Pedidos:", len(pedidos))

    validar(
        not clientes.empty
        and not productos.empty
        and not pedidos.empty,
        "Las colecciones originales no pueden estar vacias"
    )

    # ========================================================
    # T1 - Eliminar pedidos duplicados
    # ========================================================

    encabezado("T1 - Eliminar pedidos duplicados")

    pedidos_antes = len(pedidos)

    # Priorizar el identificador original de menor numero
    # Los pedidos nuevos tambien son compatibles

    pedidos["_orden_id"] = pd.to_numeric(
        pedidos["_id"].str.extract(r"(\d+)$")[0],
        errors="raise"
    )

    pedidos = (
        pedidos.sort_values(["_orden_id", "_id"])
        .drop_duplicates(
            subset=["cliente_id", "fecha"],
            keep="first"
        )
        .drop(columns=["_orden_id"])
        .reset_index(drop=True)
    )

    pedidos = pedidos.rename(
        columns={"_id": "pedido_id"}
    )

    print("Antes:", pedidos_antes)
    print("Duplicados eliminados:", pedidos_antes - len(pedidos))
    print("Despues:", len(pedidos))

    # ========================================================
    # T2 - Normalizar regiones
    # ========================================================

    encabezado("T2 - Normalizar regiones")

    regiones_antes = clientes["region"].nunique()

    clientes["region"] = (
        clientes["region"]
        .str.strip()
        .str.title()
    )

    print("Variantes originales:", regiones_antes)
    print("Regiones normalizadas:", clientes["region"].nunique())

    for region in sorted(clientes["region"].unique()):
        print("-", region)

    validar(
        clientes["region"].nunique() == 7,
        "Se esperaban siete regiones normalizadas"
    )

    # ========================================================
    # T3 - Convertir precios unitarios a numero
    # ========================================================

    encabezado("T3 - Convertir precios a numero")

    precios_texto = sum(
        isinstance(item["precio_unitario"], str)
        for items in pedidos["items"]
        for item in items
    )

    def convertir_items(items):
        tabla = pd.DataFrame(items)

        tabla["precio_unitario"] = pd.to_numeric(
            tabla["precio_unitario"],
            errors="raise"
        )

        tabla["cantidad"] = pd.to_numeric(
            tabla["cantidad"],
            errors="raise"
        )

        return tabla.to_dict("records")

    pedidos["items"] = pedidos["items"].apply(
        convertir_items
    )

    precios_texto_despues = sum(
        isinstance(item["precio_unitario"], str)
        for items in pedidos["items"]
        for item in items
    )

    print("Precios como texto antes de T3:", precios_texto)
    print("Precios como texto despues:", precios_texto_despues)

    validar(
        precios_texto_despues == 0,
        "Quedaron precios almacenados como texto"
    )

    # ========================================================
    # T4 - Convertir fechas y generar el mes
    # ========================================================

    encabezado("T4 - Convertir fechas")

    fechas_antes = pedidos["fecha"].map(
        lambda valor: isinstance(valor, str)
    ).sum()

    pedidos["fecha"] = pd.to_datetime(
        pedidos["fecha"],
        errors="raise"
    )

    pedidos["mes"] = pedidos["fecha"].dt.strftime(
        "%Y-%m"
    )

    clientes["fecha_registro"] = pd.to_datetime(
        clientes["fecha_registro"],
        errors="raise"
    )

    print("Fechas de texto antes de T4:", fechas_antes)
    print("Fechas convertidas:", len(pedidos))
    print("Tipo de fecha:", pedidos["fecha"].dtype)

    print("Meses disponibles:")
    print(sorted(pedidos["mes"].unique()))

    # ========================================================
    # T5 - Desanidar items y cruzar colecciones
    # ========================================================

    encabezado("T5 - Desanidar y cruzar colecciones")

    clientes = clientes.rename(columns={
        "_id": "cliente_id",
        "nombre": "cliente_nombre"
    })

    productos = productos.rename(columns={
        "_id": "producto_id",
        "nombre": "producto"
    })

    pedidos = pedidos.merge(
        clientes[[
            "cliente_id",
            "cliente_nombre",
            "region",
            "fecha_registro"
        ]],
        on="cliente_id",
        how="left",
        validate="many_to_one"
    )

    validar(
        pedidos["cliente_nombre"].notna().all(),
        "Existen pedidos sin cliente asociado"
    )

    pedidos["campana"] = pedidos["campana"].fillna(
        "Sin campaña"
    )

    detalle = (
        pedidos.explode("items", ignore_index=True)
        .reset_index(drop=True)
    )

    items = pd.json_normalize(detalle.pop("items"))

    detalle = pd.concat(
        [detalle, items],
        axis=1
    )

    detalle = detalle.merge(
        productos[[
            "producto_id",
            "producto",
            "categoria"
        ]],
        on="producto_id",
        how="left",
        validate="many_to_one"
    )

    validar(
        detalle["producto"].notna().all(),
        "Existen items sin producto asociado"
    )

    validar(
        detalle[["cantidad", "precio_unitario"]]
        .notna().all().all(),
        "Existen cantidades o precios invalidos"
    )

    print("Pedidos relacionados:", len(pedidos))
    print("Items desanidados:", len(detalle))
    print("Items sin producto asociado: 0")
    print("Pedidos sin cliente asociado: 0")

    # ========================================================
    # T6 - Calcular metricas
    # ========================================================

    encabezado("T6 - Calcular metricas")

    detalle["monto"] = (
        detalle["cantidad"]
        * detalle["precio_unitario"]
    )

    totales = (
        detalle.groupby("pedido_id")["monto"]
        .sum()
        .reset_index(name="total")
    )

    pedidos = pedidos.merge(
        totales,
        on="pedido_id",
        how="left",
        validate="one_to_one"
    )

    pedidos["completado"] = (
        pedidos["estado"] == "Completado"
    ).astype(int)

    pedidos["cliente_nuevo"] = (
        pedidos["fecha_registro"].dt.year == 2025
    ).astype(int)

    # Un documento por pedido, todos los estados

    pedidos_limpios = pedidos[[
        "pedido_id",
        "cliente_id",
        "cliente_nombre",
        "region",
        "fecha",
        "mes",
        "estado",
        "campana",
        "total",
        "completado",
        "cliente_nuevo"
    ]].copy()

    # Un documento por item de pedido completado

    detalle_ventas = detalle.loc[
        detalle["estado"] == "Completado",
        [
            "pedido_id",
            "mes",
            "region",
            "campana",
            "producto",
            "categoria",
            "cantidad",
            "precio_unitario",
            "monto"
        ]
    ].copy()

    completados = pedidos_limpios[
        pedidos_limpios["completado"] == 1
    ]

    validar(
        pedidos_limpios["pedido_id"].is_unique,
        "Existen pedidos duplicados"
    )

    validar(
        not pedidos_limpios.isna().any().any(),
        "Existen datos faltantes en pedidos_limpios"
    )

    validar(
        not detalle_ventas.isna().any().any(),
        "Existen datos faltantes en detalle_ventas"
    )

    ventas_totales = completados["total"].sum()
    ventas_detalle = detalle_ventas["monto"].sum()

    validar(
        abs(ventas_totales - ventas_detalle) < 0.01,
        "Los totales de ambas colecciones no coinciden"
    )

    print("Pedidos limpios:", len(pedidos_limpios))
    print("Pedidos completados:", len(completados))
    print("Items de ventas completadas:", len(detalle_ventas))

    # ========================================================
    # LOAD - Cargar datos en mercabox_analitica
    # ========================================================

    encabezado("LOAD - MongoDB Atlas")

    registros_pedidos = pedidos_limpios.to_dict("records")
    registros_detalle = detalle_ventas.to_dict("records")

    # Convertir Timestamp de Pandas a datetime de Python
    # para almacenar las fechas como BSON Date

    for registro in registros_pedidos:
        registro["fecha"] = registro["fecha"].to_pydatetime()

    # Reemplazar los datos analiticos sin duplicarlos.
    # No se modifican las colecciones originales.

    for nombre, registros in [
        ("pedidos_limpios", registros_pedidos),
        ("detalle_ventas", registros_detalle)
    ]:
        coleccion = destino[nombre]

        coleccion.delete_many({})

        if registros:
            coleccion.insert_many(registros)

        cantidad = coleccion.count_documents({})

        validar(
            cantidad == len(registros),
            f"Conteo incorrecto en {nombre}"
        )

        print(f"{nombre}: {cantidad} documentos")

    # ========================================================
    # VALIDACION FINAL Y KPIs
    # ========================================================

    encabezado("VALIDACION FINAL Y KPIs")

    ticket_promedio = completados["total"].mean()

    tasa_conversion = (
        pedidos_limpios["completado"].mean() * 100
    )

    clientes_nuevos = (
        pedidos_limpios["cliente_nuevo"].mean() * 100
    )

    print("K1 - Ventas totales:", round(ventas_totales, 2))
    print("K2 - Ticket promedio:", round(ticket_promedio, 2))
    print("K3 - Tasa de conversion:", round(tasa_conversion, 2), "%")
    print("K4 - Pedidos clientes nuevos:", round(clientes_nuevos, 2), "%")

    print("\nTotales entre colecciones: COINCIDEN")
    print("Duplicados en pedidos_limpios: 0")
    print("Datos originales conservados:")
    print("Clientes:", origen.clientes.count_documents({}))
    print("Productos:", origen.productos.count_documents({}))
    print("Pedidos:", origen.pedidos.count_documents({}))

    print("\nETL FINALIZADO CORRECTAMENTE")

finally:
    client.close()
