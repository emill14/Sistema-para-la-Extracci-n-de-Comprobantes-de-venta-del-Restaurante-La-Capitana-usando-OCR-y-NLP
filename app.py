import streamlit as st
import pandas as pd
import cv2
import pytesseract
import re
import numpy as np
from PIL import Image
from collections import Counter
import pytesseract

pytesseract.pytesseract.tesseract_cmd = (
    r'C:\Program Files\Tesseract-OCR\tesseract.exe'
)

print(pytesseract.get_tesseract_version())

# =========================================
# CONFIGURACIÓN
# =========================================

st.set_page_config(
    page_title="Sistema OCR + NLP",
    layout="wide"
)

st.title("📄 Sistema Inteligente OCR + NLP")
st.subheader("Extracción y análisis de comprobantes")

# =========================================
# PRODUCTOS NLP
# =========================================

Productos_restaurante = {
    "gyozas": "Entrada",
    "ceviche": "Entrada",
    "arroz marinero": "Fondo",
    "chicha": "Bebida",
    "inca cola": "Bebida",
    "coca cola": "Bebida",
    "lomo saltado": "Fondo",
    "tortitas": "Entrada",
    "norteñisimo": "Fondo",
    "agua": "Bebida",
    "chilcano": "Coctel",
    "tiradito": "Entrada",
    "causa": "Entrada",
    "empanadas": "Entrada",
    "caigua": "Fondo",
    "wantanes": "Entrada",
    "chaufa": "Fondo",
    "pilsen": "Cerveza",
    "arroz verde": "Fondo",
    "crudo chalaco": "Entrada",
    "tamal verde": "Entrada",
    "tacu tacu": "Fondo",
    "seco norteño": "Fondo",
    "pisco": "Coctel",
    "crema": "Postre",
    "ocopa": "Entrada",
    "capi tonic": "Coctel",
    "conchas": "Entrada",
    "cafe": "Bebidas",
    "saltado": "Fondo",
    "cau cau": "Fondo",
    "carajillo": "Coctel",
    "cusqueña": "Cerveza",
    "suspiro": "Postre",
    "picante": "Fondo",
    "baltasar": "Vino",
    "capitan": "Coctel",
    "la capitana": "Coctel",
    "Jalea": "Fondo",
    "atardecer": "Coctel",
    "cuba libre": "Coctel" 
}

# =========================================
# FUNCIONES
# =========================================

def limpiar_texto(texto):

    texto = texto.lower()

    texto = re.sub(
        r'[^a-zA-Z0-9áéíóúñ\s./]',
        ' ',
        texto
    )

    texto = re.sub(
        r'\s+',
        ' ',
        texto
    )

    return texto.strip()

# -----------------------------------------

def extraer_total(texto):

    patrones = [

        r'total\s*s/?\s*(\d+\.\d{2})',
        r'importe total\s*(\d+\.\d{2})',
        r'total pagar\s*(\d+\.\d{2})'

    ]

    totales = []

    for patron in patrones:

        encontrados = re.findall(
            patron,
            texto
        )

        for e in encontrados:

            try:
                totales.append(float(e))
            except:
                pass

    if totales:
        return max(totales)

    return "No encontrado"

# -----------------------------------------

def extraer_propina(texto):

    patrones = [

        r'Propina\s*s/?\s*(\d+\.\d{2})',
        r'tip\s*s/?\s*(\d+\.\d{2})',
        r'service\s*(\d+\.\d{2})'

    ]

    for patron in patrones:

        resultado = re.search(
            patron,
            texto
        )

        if resultado:
            return resultado.group(1)

    return "No encontrada"

# -----------------------------------------

def detectar_metodo_pago(texto):

    patrones = {

        "VISA": r'visa',
        "MASTERCARD": r'master',
        "YAPE": r'yape',
        "PLIN": r'plin',
        "EFECTIVO": r'efectivo|cash'

    }

    for metodo, patron in patrones.items():

        if re.search(patron, texto):
            return metodo

    return "No detectado"

# -----------------------------------------

def detectar_productos(texto):

    encontrados = []

    for producto, categoria in Productos_restaurante.items():

        if re.search(rf'\b{producto}\b', texto):

            encontrados.append(
                f"{producto} ({categoria})"
            )

    return encontrados

# =========================================
# SUBIR ARCHIVOS
# =========================================

archivos = st.file_uploader(

    "📤 Cargar imágenes",
    type=["jpg", "jpeg", "png"],
    accept_multiple_files=True

)

# =========================================
# PROCESAMIENTO
# =========================================

resultados = []

if archivos:

    for archivo in archivos:

        st.divider()

        st.subheader(f"📄 {archivo.name}")

        imagen_pil = Image.open(archivo)

        st.image(
            imagen_pil,
            width=350
        )

        imagen = np.array(imagen_pil)

        # =====================================
        # PREPROCESAMIENTO
        # =====================================

        gris = cv2.cvtColor(
            imagen,
            cv2.COLOR_BGR2GRAY
        )

        gris = cv2.GaussianBlur(
            gris,
            (5,5),
            0
        )

        _, thresh = cv2.threshold(
            gris,
            150,
            255,
            cv2.THRESH_BINARY
        )

        # =====================================
        # OCR
        # =====================================

        texto = pytesseract.image_to_string(
            thresh,
            lang="spa"
        )

        st.subheader("📝 Texto Extraído")

        st.text_area(
            "",
            texto,
            height=200
        )

        # =====================================
        # LIMPIEZA
        # =====================================

        texto_limpio = limpiar_texto(texto)

        st.subheader("🧹 Texto Limpio")

        st.text_area(
            "",
            texto_limpio,
            height=150
        )

        # =====================================
        # NLP
        # =====================================

        productos = detectar_productos(
            texto_limpio
        )

        total = extraer_total(
            texto_limpio
        )

        propina = extraer_propina(
            texto_limpio
        )

        metodo_pago = detectar_metodo_pago(
            texto_limpio
        )

        # =====================================
        # RESULTADOS NLP
        # =====================================

        st.subheader("🧠 Resultado NLP")

        col1, col2 = st.columns(2)

        col1.write(f"💳 Método Pago: {metodo_pago}")
        col1.write(f"💰 Total: {total}")
        col1.write(f"🎁 Propina: {propina}")

        col2.write("🍽 Productos Detectados")

        for p in productos:
            col2.write(f"- {p}")

        # =====================================
        # GUARDAR
        # =====================================

        resultados.append({

            "archivo": archivo.name,
            "texto_extraido": texto,
            "texto_limpio": texto_limpio,
            "productos": ", ".join(productos),
            "metodo_pago": metodo_pago,
            "total": total,
            "propina": propina

        })

# =========================================
# DATAFRAME
# =========================================

if resultados:

    st.divider()

    st.subheader("📊 Resultados Finales")

    df = pd.DataFrame(resultados)

    st.dataframe(df)

    # =====================================
    # DESCARGAR CSV
    # =====================================

    csv = df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(

        "⬇ Descargar Resultados CSV",
        csv,
        "resultados_ocr.csv",
        "text/csv"

    )