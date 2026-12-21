import os
import datetime
import requests
from zoneinfo import ZoneInfo

TOKEN_BOT = "9143843862:AAG-pgnxNMmpPtSypv8GupIy5gA6mQLrMyA"
CHAT_ID = "8975719942"

plan_comidas = {
    "lunes": {
        "desayuno": {"plato": "Tostadas de pan integral con palta y 2 huevos revueltos e infusión.", "hora": "07:30"},
        "almuerzo": {"plato": "Filet de merluza o caballa al horno con ensalada de hojas verdes, tomate y arroz integral.", "hora": "10:00"},
        "merienda": {"plato": "Yogur natural con un puñado de nueces y arándanos.", "hora": "16:00"},
        "cena": {"plato": "Pechuga de pollo a la plancha con calabaza y brócoli al vapor.", "hora": "19:00"}
    },
    "martes": {
        "desayuno": {"plato": "Avena cocida (en agua o leche) con semillas de chía, canela y banana en rodajas.", "hora": "07:30"},
        "almuerzo": {"plato": "Ensalada completa de lentejas, zanahoria rallada, morrón, huevo duro y aceite de oliva.", "hora": "10:00"},
        "merienda": {"plato": "Tostada integral con queso untable descremado + rooibos o manzanilla.", "hora": "16:00"},
        "cena": {"plato": "Omelette de espinaca y champiñones con ensalada de rúcula y tomates cherry.", "hora": "19:00"}
    },
    "miercoles": {
        "desayuno": {"plato": "Pan integral con pasta de maní natural (sin azúcar) y rodajas de manzana.", "hora": "07:30"},
        "almuerzo": {"plato": "Salmón, trucha o atún al natural con quinoa y vegetales salteados (zucchini, cebolla).", "hora": "10:00"},
        "merienda": {"plato": "Un puñado de almendras y 1 fruta fresca (mandarina, pera o kiwi).", "hora": "16:00"},
        "cena": {"plato": "Un puñado de almendras y 1 fruta fresca (mandarina, pera o kiwi).", "hora": "19:00"}
    },
    "jueves": {
        "desayuno": {"plato": "Yogur natural con avena, semillas de lino molidas y frutillas.", "hora": "07:30"},
        "almuerzo": {"plato": "Guiso ligero de garbanzos con espinaca, tomate triturado, calabaza y pollo desmenuzado.", "hora": "10:00"},
        "merienda": {"plato": "Hummus de garbanzos con bastones de zanahoria y apio + té de tilo.", "hora": "16:00"},
        "cena": {"plato": "Filet de pescado blanco al limón con puré mixto de papa y coliflor.", "hora": "19:00"}
    },
    "viernes": {
        "desayuno": {"plato": "Tostadas integrales con ricotta o queso fresco, tomate y orégano.", "hora": "07:30"},
        "almuerzo": {"plato": "Bifecito de lomo o cuadril magro con ensalada de remolacha, hojas verdes y choclo.", "hora": "10:00"},
        "merienda": {"plato": "1 banana con 1 o 2 cuadritos de chocolate amargo (+70% cacao).", "hora": "16:00"},
        "cena": {"plato": "Tortilla de papas y cebolla hecha al horno con ensalada verde.", "hora": "19:00"}
    },
    "sabado": {
        "desayuno": {"plato": "Panqueques de avena y banana (hechos con huevo y avena) + infusión.", "hora": "07:30"},
        "almuerzo": {"plato": "Caballa o sardinas con ensalada de porotos blancos, cebolla morada, perejil y limón.", "hora": "10:00"},
        "merienda": {"plato": "Licuado de frutas con agua o leche y 1 cucharada de semillas de chía.", "hora": "16:00"},
        "cena": {"plato": "Pechuga de pollo al horno con berenjenas, morrones y cebollas asadas.", "hora": "19:00"}
    },
    "domingo": {
        "desayuno": {"plato": "Huevos revueltos con tomate y tostadas de pan de masa madre o integral.", "hora": "07:30"},
        "almuerzo": {"plato": "Fideos integrales con salsa de tomate casera, albóndigas de carne magra y albahaca.", "hora": "10:00"},
        "merienda": {"plato": "Yogur natural con frutas picadas y semillas de girasol.", "hora": "16:00"},
        "cena": {"plato": "Sopa crema de calabaza y zanahoria con semillas de zapallo y una porción de queso magro.", "hora": "19:00"}
    }
}

DIAS_SEMANA = {
    0: "lunes", 1: "martes", 2: "miercoles", 3: "jueves",
    4: "viernes", 5: "sabado", 6: "domingo"
}

def enviar_telegram(mensaje):
    base_url = "https://" + "api.telegram.org/bot"
    url = f"{base_url}{TOKEN_BOT}/sendMessage"
    datos = {
        "chat_id": CHAT_ID,
        "text": mensaje,
        "parse_mode": "Markdown"
    }
    # Solo usa el proxy si detecta que está corriendo en PythonAnywhere
    proxies = None
    if "PYTHONANYWHERE_DOMAIN" in os.environ:
        proxies = {
            "http": "http://proxy.server:3128",
            "https": "http://proxy.server:3128"
        }

    try:
        respuesta = requests.post(url, data=datos, proxies=proxies, timeout=15)
        if respuesta.status_code == 200:
            print("📲 ¡Aviso enviado correctamente!")
        else:
            print(f"⚠️ Error de Telegram ({respuesta.status_code}): {respuesta.text}")
    except Exception as e:
        print(f"❌ Error de conexión: {e}")

def revisar_comida():
    zona_horaria = ZoneInfo("America/Argentina/Buenos_Aires")
    ahora = datetime.datetime.now(zona_horaria)
    dia_actual = DIAS_SEMANA[ahora.weekday()]
    comidas_hoy = plan_comidas.get(dia_actual, {})
    
    # Detecta si apretaste el botón "Run workflow" manualmente en GitHub
    es_manual = os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"

    for comida, info in comidas_hoy.items():
        hora_obj = datetime.datetime.strptime(info["hora"], "%H:%M").time()
        hora_comida = datetime.datetime.combine(ahora.date(), hora_obj, tzinfo=zona_horaria)
        diferencia_minutos = (ahora - hora_comida).total_seconds() / 60

        # Envía si está en horario O si lo ejecutaste manualmente para probar
        if (-5 <= diferencia_minutos < 45) or es_manual:
            mensaje = (
                f"⏰ *¡HORA DE COMER!* ({info['hora']})\n"
                f"📅 *Día:* {dia_actual.capitalize()}\n"
                f"🍽️ *{comida.capitalize()}:* {info['plato']}"
            )
            enviar_telegram(mensaje)
if __name__ == "__main__":
    revisar_comida()
