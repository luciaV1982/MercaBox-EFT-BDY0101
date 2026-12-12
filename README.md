# MercaBox | NoSQL Analytics

**Evaluación Final Transversal — BDY0101 · Bases de Datos No Relacionales**  
**Duoc UC | Amparo Lucía Villalobos Ospina | Diciembre 2026**

Solución de almacenamiento, procesamiento y análisis de datos comerciales mediante MongoDB Atlas, Python y un dashboard de indicadores de ventas.

**MongoDB Atlas · Python · PyMongo · Pandas · Flask · Atlas Charts**

## Contenido

- [1. Objetivo](#1-objetivo)
- [2. Resultados del proyecto](#2-resultados-del-proyecto)
- [3. Arquitectura de la solución](#3-arquitectura-de-la-solución)
- [4. Estructura del repositorio](#4-estructura-del-repositorio)
- [5. Instalación y configuración](#5-instalación-y-configuración)
- [6. Modelo de datos y consultas](#6-modelo-de-datos-y-consultas)
- [7. Proceso ETL y calidad de datos](#7-proceso-etl-y-calidad-de-datos)
- [8. API REST](#8-api-rest)
- [9. Dashboard de inteligencia de negocios](#9-dashboard-de-inteligencia-de-negocios)
- [10. Prueba de actualización](#10-prueba-de-actualización)
- [11. Controles y mejoras de implementación](#11-controles-y-mejoras-de-implementación)
- [12. Evidencias y limitaciones](#12-evidencias-y-limitaciones)
- [13. Autora](#13-autora)

---

## 1. Objetivo

Transformar los datos originales de clientes, productos y pedidos en información analítica confiable, aplicando consultas NoSQL, operaciones CRUD, controles de calidad, un proceso ETL, una API REST y visualizaciones de negocio.

## 2. Resultados del proyecto

| Indicador | Carga inicial | Después de incorporar 10 pedidos |
| --- | ---: | ---: |
| Pedidos originales | 1.525 | 1.535 |
| Pedidos limpios | 1.500 | 1.510 |
| Pedidos completados | 1.219 | 1.229 |
| Detalles de ventas completadas | 2.103 | 2.113 |
| K1 — Ventas totales (CLP) | $117.482.100 | $119.065.900 |
| K2 — Ticket promedio (CLP) | $96.375,80 | $96.880,31 |
| K3 — Tasa de conversión | 81,27 % | 81,39 % |
| K4 — Pedidos de clientes nuevos | 21,67 % | 21,72 % |

Las ventas aumentaron $1.583.800 (+1,35 %) tras incorporar los diez pedidos completados. El ETL se ejecutó nuevamente sin cambios de código y la API devolvió los indicadores actualizados.

## 3. Arquitectura de la solución

```mermaid
flowchart LR
    A[Datos del caso] --> B[(MongoDB Atlas: mercabox)]
    B --> C[Python: consultas y CRUD]
    B --> D[Python: diagnóstico y ETL]
    D --> E[(mercabox_analitica)]
    E --> F[API REST Flask]
    E --> G[Atlas Charts]
    H[Diez pedidos adicionales] --> B
```

| Tecnología | Responsabilidad |
| --- | --- |
| MongoDB Atlas | Almacenamiento de documentos y colecciones analíticas |
| Python 3.14 | Ejecución de los scripts |
| PyMongo | Conexión, consultas y operaciones MongoDB |
| Pandas | Procesamiento y transformación de datos |
| Flask | Exposición de indicadores mediante API REST |
| Python-dotenv | Lectura de variables de entorno |
| Atlas Charts | Visualización de indicadores y análisis comercial |

## 4. Estructura del repositorio

```text
.
├── 02_Scripts/
│   ├── consultas.py
│   ├── crud.py
│   ├── diagnostico.py
│   ├── etl.py
│   └── api.py
├── 03_Dashboard/
│   └── MercaBox_Dashboard.charts
├── 04_Evidencias/
├── datos/
│   ├── cargar.py
│   └── agregar_pedidos.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

El directorio `datos/` contiene los recursos del caso utilizados para la carga y la prueba de actualización. El entorno virtual, las credenciales y el material docente original se mantienen fuera del control de versiones.

## 5. Instalación y configuración

Requisitos: Python, PowerShell y acceso autorizado a un proyecto de MongoDB Atlas con una base de datos de laboratorio. Los siguientes comandos se ejecutan desde la raíz del repositorio.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Editar `.env` localmente y reemplazar los valores ficticios por la URI del entorno propio:

```dotenv
MONGODB_URI=mongodb+srv://USUARIO:CONTRASENA@CLUSTER.mongodb.net/
```

No publicar este archivo ni utilizar credenciales de terceros. Configurar el usuario de base de datos y la lista de acceso de red de Atlas antes de ejecutar los scripts.

### Carga inicial

**Advertencia:** utilizar exclusivamente una base de laboratorio propia. Revisar el comportamiento del script original antes de ejecutarlo sobre una base que ya contiene datos. No repetir la carga inicial después de la prueba de actualización.

Los scripts originales del caso utilizan `MONGO_URI`, mientras que la configuración local del proyecto utiliza `MONGODB_URI`. La siguiente instrucción adapta la variable durante la ejecución, sin modificar el código docente:

```powershell
.\.venv\Scripts\python.exe -c "from dotenv import load_dotenv; import os; import runpy; load_dotenv(); os.environ['MONGO_URI'] = os.environ['MONGODB_URI']; runpy.run_path('datos/cargar.py', run_name='__main__')"
```

<details>
<summary>Ver configuración y validación de la carga inicial (E01, E05)</summary>

**E01 — Cluster M0**

![Cluster M0](04_Evidencias/E01_Cluster_M0_MercaBox.png)

*Instancia de MongoDB Atlas utilizada en el laboratorio.*

---

**E05 — Colecciones y conteos**

![Colecciones y conteos](04_Evidencias/E05_Validacion_Colecciones_Conteos.png)

*Verificación de 200 clientes, 60 productos y 1.525 pedidos originales.*

</details>

## 6. Modelo de datos y consultas

La base operacional `mercabox` contiene tres colecciones:

| Colección | Documentos iniciales | Contenido |
| --- | ---: | --- |
| `clientes` | 200 | Identificación, nombre, correo, región y fecha de registro |
| `productos` | 60 | Identificación, nombre, categoría y precio |
| `pedidos` | 1.525 | Cliente, fecha, estado, campaña y arreglo de ítems |

Los pedidos contienen referencias a clientes y productos. Los ítems se almacenan como documentos embebidos en un arreglo, que posteriormente se transforma para el análisis de ventas.

```powershell
.\.venv\Scripts\python.exe .\02_Scripts\consultas.py
.\.venv\Scripts\python.exe .\02_Scripts\crud.py
```

| Consulta | Propósito |
| --- | --- |
| Q1 | Filtrar pedidos completados y proyectar campos relevantes |
| Q2 | Identificar los cinco productos principales por unidades |
| Q3 | Agrupar ventas por mes |
| Q4 | Relacionar pedidos y clientes para analizar regiones mediante `$lookup` |

La prueba CRUD verifica creación, lectura, actualización y eliminación. Se restauró el precio del producto utilizado en la prueba y se eliminó el cliente de prueba. Ejecutar CRUD solo en un entorno autorizado de laboratorio.

### Evidencias de consultas NoSQL

<details>
<summary>Ver las cuatro consultas Q1–Q4 (E06–E09)</summary>

**E06 — Q1 — Filtro y proyección**

![Q1 — Filtro y proyección](04_Evidencias/E06_Q1_Filtro_Proyeccion.png)

*Recuperación de pedidos completados mediante filtro y selección de campos.*

---

**E07 — Q2 — Top 5 por unidades**

![Q2 — Top 5 por unidades](04_Evidencias/E07_Q2_Top5_Productos_Unidades.png)

*Ranking de productos por unidades en los datos operacionales.*

---

**E08 — Q3 — Ventas mensuales**

![Q3 — Ventas mensuales](04_Evidencias/E08_Q3_Ventas_Por_Mes.png)

*Agrupación mensual sobre los datos operacionales.*

---

**E09 — Q4 — Pedidos por región**

![Q4 — Pedidos por región](04_Evidencias/E09_Q4_Lookup_Pedidos_Region.png)

*Relación entre pedidos y clientes con $lookup, previa a la normalización.*

</details>

### Evidencias CRUD

<details>
<summary>Ver creación, lectura, actualización y eliminación (E10–E12)</summary>

**E10 — CRUD — Create y Read**

![CRUD — Create y Read](04_Evidencias/E10_CRUD_Create_Read.png)

*Creación y lectura de un cliente de prueba.*

---

**E11 — CRUD — Update**

![CRUD — Update](04_Evidencias/E11_CRUD_Update.png)

*Actualización controlada del precio de un producto.*

---

**E12 — CRUD — Delete e integridad**

![CRUD — Delete e integridad](04_Evidencias/E12_CRUD_Delete_Integridad.png)

*Eliminación del cliente de prueba y comprobación de integridad.*

</details>


## 7. Proceso ETL y calidad de datos

```powershell
.\.venv\Scripts\python.exe .\02_Scripts\diagnostico.py
.\.venv\Scripts\python.exe .\02_Scripts\etl.py
```

| Transformación | Resultado inicial validado |
| --- | --- |
| T1 — Deduplicación | 25 pedidos duplicados retirados del conjunto analítico |
| T2 — Normalización de regiones | 17 variantes reducidas a 7 regiones |
| T3 — Conversión de precios | 270 precios de texto después de deduplicar, convertidos a valores numéricos |
| T4 — Conversión de fechas | 1.500 fechas convertidas y verificadas como BSON Date |
| T5 — Desanidación y enriquecimiento | 2.601 ítems relacionados con clientes y productos, sin referencias faltantes detectadas |
| T6 — Selección de ventas completadas | 1.219 pedidos y 2.103 detalles de ventas |

La salida se almacena en `mercabox_analitica`, en las colecciones `pedidos_limpios` y `detalle_ventas`. La separación entre datos operacionales y analíticos permite conservar las colecciones originales durante el ETL.

Se verificaron conteos, totales monetarios, ausencia de duplicados y tipos BSON. La reejecución del ETL fue validada sin duplicar los registros analíticos.

### Diagnóstico y controles de calidad

<details>
<summary>Ver diagnóstico y transformaciones (E13–E15)</summary>

**E13 — Diagnóstico de calidad**

![Diagnóstico de calidad](04_Evidencias/E13_Diagnostico_Calidad_Datos.png)

*Identificación de duplicados, variantes regionales y tipos de datos inconsistentes.*

---

**E14 — ETL — T1 a T3**

![ETL — T1 a T3](04_Evidencias/E14_ETL_T1_T2_T3_Limpieza.png)

*Deduplicación, normalización de regiones y conversión de precios.*

---

**E15 — ETL — T4 a T6**

![ETL — T4 a T6](04_Evidencias/E15_ETL_T4_T5_T6_Transformaciones.png)

*Conversión de fechas, desanidación, enriquecimiento y selección de ventas completadas.*

</details>

### Validación de la salida analítica

**E17 — Idempotencia y tipos BSON**

![Idempotencia y tipos BSON](04_Evidencias/E17_ETL_Idempotencia_Validacion_BSON.png)

*Reejecución sin duplicados analíticos y comprobación de fechas BSON.*

<details>
<summary>Ver colecciones analíticas en Atlas (E18)</summary>

**E18 — Colecciones analíticas**

![Colecciones analíticas](04_Evidencias/E18_Colecciones_Analiticas_Atlas.png)

*Verificación de las colecciones de destino en MongoDB Atlas.*

</details>


## 8. API REST

Iniciar el servidor de desarrollo local:

```powershell
.\.venv\Scripts\python.exe .\02_Scripts\api.py
```

| Método | Endpoint | Función |
| --- | --- | --- |
| GET | `/kpis` | Recuperar los cuatro indicadores de negocio |
| GET | `/top-productos` | Recuperar los productos principales por monto de ventas |

Pruebas desde otra terminal:

```powershell
Invoke-RestMethod http://127.0.0.1:5000/kpis
Invoke-RestMethod http://127.0.0.1:5000/top-productos
```

Ambos endpoints fueron probados con respuesta HTTP 200. El servidor Flask se utiliza en forma local para fines académicos, no como despliegue de producción.

<details>
<summary>Ver respuestas de los endpoints iniciales (E20–E21)</summary>

**E20 — API — KPIs iniciales**

![API — KPIs iniciales](04_Evidencias/E20_API_Endpoint_KPIs.png)

*Respuesta del endpoint /kpis con los valores iniciales.*

---

**E21 — API — Top productos**

![API — Top productos](04_Evidencias/E21_API_Endpoint_Top_Productos.png)

*Respuesta del endpoint /top-productos, ordenado por monto de ventas.*

</details>


## 9. Dashboard de inteligencia de negocios

El panel de Atlas Charts contiene nueve visualizaciones: cuatro KPIs y cinco gráficos analíticos.

| KPI | Meta | Resultado final | Cumplimiento |
| --- | ---: | ---: | --- |
| K1 — Ventas totales | ≥ $110.000.000 | $119.065.900 | Cumplida |
| K2 — Ticket promedio | ≥ $100.000 | $96.880,31 | No alcanzada |
| K3 — Tasa de conversión | ≥ 80 % | 81,39 % | Cumplida |
| K4 — Pedidos de clientes nuevos | ≥ 25 % | 21,72 % | No alcanzada |

K3 representa la proporción de pedidos completados sobre el total de pedidos limpios, no la conversión de visitas web en compras. K4 se calcula mediante el indicador `cliente_nuevo` de los pedidos limpios.

Las visualizaciones complementarias presentan ventas por mes, categoría, región y campaña, además del Top 10 de clientes por monto comprado. El filtro regional vincula ambas fuentes analíticas. Los KPIs utilizan formato condicional según sus metas.

### Filtro regional

<details>
<summary>Ver prueba del filtro Metropolitana (E23)</summary>

**E23 — Filtro regional**

![Filtro regional](04_Evidencias/E23_Dashboard_Filtro_Region_Metropolitana.png)

*Validación del filtro Metropolitana vinculado a las fuentes analíticas.*

</details>

### Dashboard antes de la actualización

**E25 — Dashboard inicial**

![Dashboard inicial](04_Evidencias/E25_Dashboard_Completo_Antes_Actualizacion.png)

*Vista completa del panel antes de incorporar los diez pedidos.*


### Dashboard después de la actualización

**E29 — Dashboard actualizado**

![Dashboard actualizado](04_Evidencias/E29_Dashboard_Despues_Actualizacion.png)

*Vista posterior al refresco de Atlas Charts, con los indicadores actualizados.*


El archivo exportado [MercaBox_Dashboard.charts](03_Dashboard/MercaBox_Dashboard.charts) conserva la configuración del panel. Su importación en otro proyecto no fue validada; puede requerir configurar nuevamente las fuentes de datos y permisos.

## 10. Prueba de actualización

Sobre la carga inicial ya validada, se incorporaron diez pedidos adicionales utilizando el script del caso:

```powershell
.\.venv\Scripts\python.exe -c "from dotenv import load_dotenv; import os; import runpy; load_dotenv(); os.environ['MONGO_URI'] = os.environ['MONGODB_URI']; runpy.run_path('datos/agregar_pedidos.py', run_name='__main__')"
.\.venv\Scripts\python.exe .\02_Scripts\etl.py
```

El script de incorporación utiliza identificadores fijos y operaciones de reemplazo con `upsert` para los diez pedidos. La prueba verificó el aumento de 1.525 a 1.535 pedidos originales, la conservación de los 200 clientes y 60 productos, y la actualización de las colecciones analíticas sin duplicados.

<details>
<summary>Ver incorporación de pedidos, ETL y API actualizados (E26–E28)</summary>

**E26 — Incorporación de pedidos**

![Incorporación de pedidos](04_Evidencias/E26_Incorporacion_Diez_Pedidos.png)

*Validación de diez nuevos pedidos y conservación de los conteos de clientes y productos.*

---

**E27 — ETL actualizado**

![ETL actualizado](04_Evidencias/E27_ETL_Actualizacion_Nuevos_Pedidos.png)

*Reejecución del ETL y validación de 1.510 pedidos limpios y 2.113 detalles.*

---

**E28 — API actualizada**

![API actualizada](04_Evidencias/E28_API_KPIs_Actualizados.png)

*Confirmación de los cuatro KPIs posteriores a la incorporación de pedidos.*

</details>


### Impacto de la actualización

| Indicador | Variación |
| --- | ---: |
| Pedidos limpios | +10 |
| Detalles de ventas completadas | +10 |
| Ventas totales | +$1.583.800 (+1,35 %) |
| Ticket promedio | +$504,51 |
| Tasa de conversión | +0,12 puntos porcentuales |
| Pedidos de clientes nuevos | +0,05 puntos porcentuales |

Se alcanzaron dos de las cuatro metas del panel. El ticket promedio y la proporción de pedidos de clientes nuevos mejoraron, pero permanecieron bajo sus respectivas metas.

El dashboard se verificó posteriormente con los resultados actualizados. La actualización del ETL se realiza mediante ejecución manual del script; no se implementó una automatización programada ni procesamiento en tiempo real. Atlas Charts se configuró con una antigüedad máxima de caché de cuatro horas en el entorno utilizado.

## 11. Controles y mejoras de implementación

| Control o mejora | Beneficio |
| --- | --- |
| Variables de entorno y exclusiones Git | Protección de la cadena de conexión |
| Adaptación de variables sin cambiar los scripts docentes | Compatibilidad entre la configuración local y los recursos originales |
| Diagnóstico previo a la transformación | Identificación y cuantificación de problemas de calidad |
| Separación operacional y analítica | Preservación de los datos de origen durante el ETL |
| Verificación de tipos BSON, conteos y totales | Mayor confiabilidad de los resultados |
| Validación de reejecución del ETL | Prevención de duplicados analíticos |
| Comprobación de nombres de clientes para el ranking | Prevención de agrupaciones ambiguas en el conjunto evaluado |
| Formato condicional de KPIs | Identificación visual de cumplimiento de metas |
| Filtro regional vinculado y comprobación independiente | Coherencia entre fuentes de datos y resultados |
| Exportación del dashboard | Conservación de su configuración |
| Validación de caché de Atlas Charts | Distinción entre datos actualizados y refresco visual |
| Registro de dependencias y evidencias | Reproducibilidad y trazabilidad académica |

## 12. Evidencias y limitaciones

### Índice completo de las 29 evidencias

Se incluyen 22 capturas integradas en las secciones técnicas, y este índice permite consultar las 29 individualmente.

| ID | Evidencia | Qué demuestra |
| --- | --- | --- |
| E01 | [Cluster M0](04_Evidencias/E01_Cluster_M0_MercaBox.png) | Instancia de MongoDB Atlas utilizada en el laboratorio. |
| E02 | [Usuario de base de datos](04_Evidencias/E02_Usuario_Base_Datos.png) | Configuración del usuario de acceso a la base. |
| E03 | [Acceso de red](04_Evidencias/E03_Configuracion_Acceso_Red.png) | Configuración de la lista de acceso de Atlas. |
| E04 | [Carga inicial](04_Evidencias/E04_Carga_Inicial_MercaBox.png) | Ejecución del script original de carga. |
| E05 | [Colecciones y conteos](04_Evidencias/E05_Validacion_Colecciones_Conteos.png) | Verificación de 200 clientes, 60 productos y 1.525 pedidos originales. |
| E06 | [Q1 — Filtro y proyección](04_Evidencias/E06_Q1_Filtro_Proyeccion.png) | Recuperación de pedidos completados mediante filtro y selección de campos. |
| E07 | [Q2 — Top 5 por unidades](04_Evidencias/E07_Q2_Top5_Productos_Unidades.png) | Ranking de productos por unidades en los datos operacionales. |
| E08 | [Q3 — Ventas mensuales](04_Evidencias/E08_Q3_Ventas_Por_Mes.png) | Agrupación mensual sobre los datos operacionales. |
| E09 | [Q4 — Pedidos por región](04_Evidencias/E09_Q4_Lookup_Pedidos_Region.png) | Relación entre pedidos y clientes con $lookup, previa a la normalización. |
| E10 | [CRUD — Create y Read](04_Evidencias/E10_CRUD_Create_Read.png) | Creación y lectura de un cliente de prueba. |
| E11 | [CRUD — Update](04_Evidencias/E11_CRUD_Update.png) | Actualización controlada del precio de un producto. |
| E12 | [CRUD — Delete e integridad](04_Evidencias/E12_CRUD_Delete_Integridad.png) | Eliminación del cliente de prueba y comprobación de integridad. |
| E13 | [Diagnóstico de calidad](04_Evidencias/E13_Diagnostico_Calidad_Datos.png) | Identificación de duplicados, variantes regionales y tipos de datos inconsistentes. |
| E14 | [ETL — T1 a T3](04_Evidencias/E14_ETL_T1_T2_T3_Limpieza.png) | Deduplicación, normalización de regiones y conversión de precios. |
| E15 | [ETL — T4 a T6](04_Evidencias/E15_ETL_T4_T5_T6_Transformaciones.png) | Conversión de fechas, desanidación, enriquecimiento y selección de ventas completadas. |
| E16 | [ETL — Carga e indicadores](04_Evidencias/E16_ETL_Carga_Validacion_KPIs.png) | Carga analítica inicial y comprobación de los cuatro KPIs. |
| E17 | [Idempotencia y tipos BSON](04_Evidencias/E17_ETL_Idempotencia_Validacion_BSON.png) | Reejecución sin duplicados analíticos y comprobación de fechas BSON. |
| E18 | [Colecciones analíticas](04_Evidencias/E18_Colecciones_Analiticas_Atlas.png) | Verificación de las colecciones de destino en MongoDB Atlas. |
| E19 | [Servidor Flask](04_Evidencias/E19_API_Flask_Servidor_Activo.png) | Ejecución del servidor local de desarrollo. |
| E20 | [API — KPIs iniciales](04_Evidencias/E20_API_Endpoint_KPIs.png) | Respuesta del endpoint /kpis con los valores iniciales. |
| E21 | [API — Top productos](04_Evidencias/E21_API_Endpoint_Top_Productos.png) | Respuesta del endpoint /top-productos, ordenado por monto de ventas. |
| E22 | [KPIs iniciales](04_Evidencias/E22_Dashboard_KPIs_Iniciales.png) | Cuatro indicadores con formato condicional. |
| E23 | [Filtro regional](04_Evidencias/E23_Dashboard_Filtro_Region_Metropolitana.png) | Validación del filtro Metropolitana vinculado a las fuentes analíticas. |
| E24 | [Configuración de refresco](04_Evidencias/E24_Configuracion_Actualizacion_Automatica.png) | Antigüedad máxima de caché configurada en cuatro horas. |
| E25 | [Dashboard inicial](04_Evidencias/E25_Dashboard_Completo_Antes_Actualizacion.png) | Vista completa del panel antes de incorporar los diez pedidos. |
| E26 | [Incorporación de pedidos](04_Evidencias/E26_Incorporacion_Diez_Pedidos.png) | Validación de diez nuevos pedidos y conservación de los conteos de clientes y productos. |
| E27 | [ETL actualizado](04_Evidencias/E27_ETL_Actualizacion_Nuevos_Pedidos.png) | Reejecución del ETL y validación de 1.510 pedidos limpios y 2.113 detalles. |
| E28 | [API actualizada](04_Evidencias/E28_API_KPIs_Actualizados.png) | Confirmación de los cuatro KPIs posteriores a la incorporación de pedidos. |
| E29 | [Dashboard actualizado](04_Evidencias/E29_Dashboard_Despues_Actualizacion.png) | Vista posterior al refresco de Atlas Charts, con los indicadores actualizados. |

[Consultar carpeta completa de evidencias](04_Evidencias/). Revisar y ocultar información sensible antes de publicar las capturas.

### Alcance y limitaciones

La solución fue implementada en un entorno académico de MongoDB Atlas gratuito y una API local. El refresco visual está condicionado por la caché de Atlas Charts. No se evaluaron cargas de producción, autenticación de la API ni alta disponibilidad empresarial.

## 13. Autora

**Amparo Lucía Villalobos Ospina**  
Duoc UC — Bases de Datos No Relacionales (BDY0101)  
Evaluación Final Transversal · Diciembre 2026
