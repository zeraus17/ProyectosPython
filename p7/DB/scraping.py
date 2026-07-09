import requests
import re
import pandas as pd
from bs4 import BeautifulSoup
import time

API_KEY = '23b110f2f34c48db114a7d27bd048488b987a4343d6b0d076c27ba85468ce986'  # ← Reemplazá con tu API key de SerpAPI

provincias = [
    "Buenos Aires", "CABA", "Catamarca", "Chaco", "Chubut", "Córdoba", "Corrientes",
    "Entre Ríos", "Formosa", "Jujuy", "La Pampa", "La Rioja", "Mendoza", "Misiones",
    "Neuquén", "Río Negro", "Salta", "San Juan", "San Luis", "Santa Cruz",
    "Santa Fe", "Santiago del Estero", "Tierra del Fuego", "Tucumán"
]

data = []

def obtener_datos_web(link):
    try:
        site_response = requests.get(link, timeout=5, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(site_response.content, "html.parser")
        text = soup.get_text()

        # Búsqueda de email, teléfono y ubicación
        email = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
        telefono = re.search(r"\(?\+?\d{1,4}\)?[\s.-]?\d{2,4}[\s.-]?\d{4,6}", text)
        ubicacion = re.search(r"(?i)([A-Z][a-z]+,\s?[A-Z][a-z]+)", text)

        return {
            "Email": email.group() if email else "No encontrado",
            "Teléfono": telefono.group() if telefono else "No encontrado",
            "Ubicación": ubicacion.group() if ubicacion else "No encontrada"
        }
    except Exception as e:
        print(f"⚠️ Error al abrir página: {e}")
        return {"Email": "No encontrado", "Teléfono": "No encontrado", "Ubicación": "No encontrada"}

for provincia in provincias:
    query = f"empresas de cooperativas eléctricas {provincia} Argentina"
    print(f"\n🔍 Buscando en: {provincia}")

    params = {
        "engine": "google",
        "q": query,
        "api_key": API_KEY,
        "num": 10
    }

    try:
        response = requests.get("https://serpapi.com/search", params=params)
        results = response.json()

        for result in results.get("organic_results", []):
            nombre = result.get("title")
            link = result.get("link")

            print(f"➡️ Procesando: {nombre} - {link}")

            # Abrir cada página y extraer datos
            page_data = obtener_datos_web(link)

            data.append({
                "Nombre": nombre,
                "Ubicación": provincia,  # Usar provincia como ubicación si no se encuentra una específica
                "Email": page_data["Email"],
                "Teléfono": page_data["Teléfono"],
                "Sitio web": link
            })

        time.sleep(2)  # Pausa para evitar bloqueos

    except Exception as e:
        print(f"⚠️ Error en búsqueda: {e}")

# Guardar en Excel
df = pd.DataFrame(data)
df.to_excel("empresas.xlsx", index=False)
print("\n✅ ¡Listo! Archivo guardado como 'empresas_scrapeadas.xlsx'")
