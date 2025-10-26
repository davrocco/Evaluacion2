import requests
import urllib.parse

URL_BASE_RUTA = "https://graphhopper.com/api/1/route?"
URL_BASE_GEOCODIFICACION = "https://graphhopper.com/api/1/geocode?"
TU_CLAVE_API = "872a5e5a-0c81-47f8-ba96-544dc7a0ba8d"

traducciones = {
    "Continue onto": "Continúa por", "Turn right onto": "Gira a la derecha en",
    "Turn left onto": "Gira a la izquierda en", "Keep right onto": "Mantente a la derecha hacia",
    "Keep left onto": "Mantente a la izquierda hacia", "Arrive at destination": "Has llegado",
    "Continue": "Continúa", "Turn right": "Gira a la derecha", "Turn left": "Gira a la izquierda",
}


mapa_vehiculos = {"auto": "car", "bicicleta": "bike", "a pie": "foot"}


while True:
    print("\n--- Calculadora de Rutas ---")
   
    vehiculo_es = input("Elige vehículo (auto, bicicleta, a pie) o 's'/'salir' para terminar: ").lower()
    if vehiculo_es in ["s", "salir"]: break

    vehiculo_api = mapa_vehiculos.get(vehiculo_es, "car")
    if vehiculo_es not in mapa_vehiculos:
        print("Opción inválida, usando 'auto'.")
        vehiculo_es = "auto"

    inicio = input("Lugar de inicio (o 's'/'salir'): ")
    if inicio.lower() in ["s", "salir"]: break
    destino = input("Lugar de destino (o 's'/'salir'): ")
    if destino.lower() in ["s", "salir"]: break

    
    lat_inicio, lon_inicio, lat_destino, lon_destino = None, None, None, None
    try:
        
        url_geo_inicio = URL_BASE_GEOCODIFICACION + urllib.parse.urlencode({"q": inicio, "limit": "1", "key": TU_CLAVE_API})
        resp_inicio = requests.get(url_geo_inicio)
        if resp_inicio.status_code == 200 and resp_inicio.json().get("hits"):
            punto_inicio = resp_inicio.json()["hits"][0]["point"]
            lat_inicio, lon_inicio = punto_inicio["lat"], punto_inicio["lng"]
        else:
            print(f"No se encontraron coordenadas para el inicio (Código: {resp_inicio.status_code}).")

        if lat_inicio:
            url_geo_destino = URL_BASE_GEOCODIFICACION + urllib.parse.urlencode({"q": destino, "limit": "1", "key": TU_CLAVE_API})
            resp_destino = requests.get(url_geo_destino)
            if resp_destino.status_code == 200 and resp_destino.json().get("hits"):
                punto_destino = resp_destino.json()["hits"][0]["point"]
                lat_destino, lon_destino = punto_destino["lat"], punto_destino["lng"]
            else:
                 print(f"No se encontraron coordenadas para el destino (Código: {resp_destino.status_code}).")

    except Exception as e:
        print(f"Error buscando coordenadas: {e}")

    if lat_inicio and lat_destino:
        print("\n--- Calculando ruta... ---")
        punto_origen_url = f"&point={lat_inicio},{lon_inicio}"
        punto_destino_url = f"&point={lat_destino},{lon_destino}"
        url_ruta = URL_BASE_RUTA + urllib.parse.urlencode({"key": TU_CLAVE_API, "vehicle": vehiculo_api}) + punto_origen_url + punto_destino_url

        try:
            resp_ruta = requests.get(url_ruta)
            if resp_ruta.status_code == 200:
                datos = resp_ruta.json()
                if datos and datos.get("paths"):
                    ruta = datos["paths"][0]
                    dist_km = ruta["distance"] / 1000
                    tiempo_seg = ruta["time"] // 1000
                    horas = tiempo_seg // 3600
                    minutos = (tiempo_seg % 3600) // 60
                    segundos = tiempo_seg % 60

                    print("\n--- Ruta ---")
                    print(f"Modo: {vehiculo_es}")
                    print(f"Distancia: {dist_km:.2f} km")
                    print(f"Tiempo: {horas:02d}:{minutos:02d}:{segundos:02d}")
                    print("----------")
                    print("Instrucciones:")

                    for paso in ruta.get("instructions", []):
                        texto_orig = paso["text"]
                        dist_paso_km = paso["distance"] / 1000
                        texto_final = texto_orig 
                        for ingles, espanol in traducciones.items():
                            if texto_orig.startswith(ingles):
                                texto_final = texto_orig.replace(ingles, espanol, 1)
                                break
                        print(f"- {texto_final} ({dist_paso_km:.2f} km)")
                    print("----------")
                else:
                    print("No se pudo encontrar una ruta.")
            else:
                print(f"Error al obtener la ruta (Código: {resp_ruta.status_code}).")
        except Exception as e:
            print(f"Error calculando la ruta: {e}")
    else:
        print("Faltan coordenadas para calcular.")

print("\n¡Adiós!")