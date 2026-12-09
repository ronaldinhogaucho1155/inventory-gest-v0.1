import streamlit as st
import pandas as pd
import database as db

st.set_page_config(page_title="Stock Inteligente", layout="wide")
db.inicializar_db()

st.title("📦 Control de Stock y Predicción de Reposición")

# --- FORMULARIO ALTA DE PRODUCTO ---
with st.sidebar.expander("➕ Agregar Nuevo Producto"):
    with st.form("form_alta"):
        sku = st.text_input("SKU (ej: HW-005)")
        nombre = st.text_input("Nombre del producto")
        categoria = st.selectbox("Categoría", ["Almacenamiento", "Memorias", "Refrigeración", "Energía", "Periféricos"])
        stock = st.number_input("Stock inicial", min_value=0, value=10)
        ventas_30d = st.number_input("Ventas últimos 30 días", min_value=0, value=5)
        costo = st.number_input("Costo unitario ($)", min_value=0.1, value=15.0)
        
        if st.form_submit_button("Guardar Producto"):
            if sku and nombre:
                try:
                    db.agregar_producto(sku, nombre, categoria, stock, ventas_30d, costo)
                    st.success("Producto agregado.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error (¿SKU duplicado?): {e}")

# --- PROCESAMIENTO Y PREDICCIÓN ---
filas = db.obtener_productos()
columnas = ["ID", "SKU", "Producto", "Categoría", "Stock Actual", "Ventas (30d)", "Costo Unit. ($)"]
df = pd.DataFrame(filas, columns=columnas)

# Cálculo de ritmo diario y días estimados hasta quiebre de stock
df["Consumo Diario Prom."] = (df["Ventas (30d)"] / 30).round(2)
df["Días de Stock Restantes"] = df.apply(
    lambda row: round(row["Stock Actual"] / row["Consumo Diario Prom."], 1)
    if row["Consumo Diario Prom."] > 0 else 999,
    axis=1
)
df["Capital Inmovilizado ($)"] = (df["Stock Actual"] * df["Costo Unit. ($)"]).round(2)

def clasificar_alerta(dias):
    if dias <= 7:
        return "🔴 CRÍTICO (Reponer ya)"
    elif dias <= 15:
        return "🟡 ATENCIÓN (Stock bajo)"
    return "🟢 ÓPTIMO"

df["Estado Stock"] = df["Días de Stock Restantes"].apply(clasificar_alerta)

# --- MÉTRICAS ---
c1, c2, c3 = st.columns(3)
criticos = len(df[df["Días de Stock Restantes"] <= 7])
c1.metric("Total Productos", len(df))
c2.metric("Productos en Riesgo Crítico", criticos)
c3.metric("Capital Total en Stock", f"${df['Capital Inmovilizado ($)'].sum():,.2f}")

st.subheader("Análisis de Inventario y Proyección")
st.dataframe(df, use_container_width=True)

# --- REGISTRAR VENTA / SALIDA ---
st.divider()
st.subheader("Registrar Salida de Mercadería")
col_a, col_b, col_c = st.columns([2, 1, 1])

opciones = {f"{r['SKU']} - {r['Producto']} (Stock: {r['Stock Actual']})": r["ID"] for _, r in df.iterrows()}
seleccion = col_a.selectbox("Seleccionar producto:", list(opciones.keys()))
cant_salida = col_b.number_input("Cantidad vendida:", min_value=1, value=1)

if col_c.button("Registrar Venta", use_container_width=True):
    db.registrar_salida(opciones[seleccion], cant_salida)
    st.success("Stock actualizado y proyección recalculada.")
    st.rerun()