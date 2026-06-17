# ==========================================================
# ANALIZADOR Y OPTIMIZADOR PROFESIONAL DE WIFI Y RED LOCAL
#
# Instalar:
# pip install psutil
#
# Compatible con Windows (Requiere ejecutar como Administrador para optimizar)
# ==========================================================

import platform
import subprocess
import re
import statistics
import socket
import psutil
from datetime import datetime


# ==========================================================
# INFORMACIÓN DEL SISTEMA
# ==========================================================

def obtener_info_sistema():
    return {
        "Equipo": platform.node(),
        "Sistema": platform.system(),
        "Version": platform.version(),
        "Procesador": platform.processor(),
        "Nucleos": psutil.cpu_count(logical=True),
        "RAM_GB": round(
            psutil.virtual_memory().total / (1024 ** 3),
            2
        )
    }


# ==========================================================
# WIFI
# ==========================================================

def obtener_wifi():
    try:
        salida = subprocess.check_output(
            "netsh wlan show interfaces",
            shell=True,
            text=True,
            encoding="utf-8",
            errors="ignore"
        )

        datos = {
            "ssid": "Desconocido",
            "senal": 0,
            "radio": "Desconocido",
            "canal": "Desconocido",
            "rx": "Desconocido",
            "tx": "Desconocido"
        }

        for linea in salida.splitlines():
            if "SSID" in linea and "BSSID" not in linea:
                datos["ssid"] = linea.split(":")[-1].strip()
            elif "Signal" in linea:
                valor = re.search(r"(\d+)", linea)
                if valor:
                    datos["senal"] = int(valor.group(1))
            elif "Radio type" in linea:
                datos["radio"] = linea.split(":")[-1].strip()
            elif "Channel" in linea:
                datos["canal"] = linea.split(":")[-1].strip()
            elif "Receive rate" in linea:
                datos["rx"] = linea.split(":")[-1].strip()
            elif "Transmit rate" in linea:
                datos["tx"] = linea.split(":")[-1].strip()

        return datos
    except Exception:
        return None


# ==========================================================
# NUEVA FUNCIÓN: OPTIMIZACIÓN DE RED
# ==========================================================

def optimizar_red():
    print("\n" + "=" * 70)
    print("EJECUTANDO OPTIMIZACIÓN DE RED DE WINDOWS")
    print("=" * 70)
    
    comandos = [
        ("Vaciando caché DNS...", "ipconfig /flushdns"),
        ("Liberando dirección IP actual...", "ipconfig /release"),
        ("Renovando dirección IP (esto puede tardar unos segundos)...", "ipconfig /renew"),
        ("Restableciendo catálogo Winsock...", "netsh winsock reset"),
        ("Restableciendo pila TCP/IP...", "netsh int ip reset")
    ]
    
    for descripcion, comando in comandos:
        print(f"[*] {descripcion}")
        try:
            subprocess.run(comando, shell=True, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print("   -> [OK] Completado")
        except subprocess.CalledProcessError:
            print("   -> [ERROR] No se pudo ejecutar. ¿Abriste la terminal como Administrador?")
            
    print("\n[✓] Optimización por software finalizada.")
    print("[!] NOTA: Para aplicar por completo los cambios de Winsock, se recomienda reiniciar el equipo.")


# ==========================================================
# PING
# ==========================================================

def analizar_ping(destino="8.8.8.8", paquetes=20):
    try:
        salida = subprocess.check_output(
            f"ping {destino} -n {paquetes}",
            shell=True,
            text=True,
            encoding="utf-8",
            errors="ignore"
        )

        tiempos = []

        for linea in salida.splitlines():
            m = re.search(r"tiempo[=<](\d+)", linea)
            if m:
                tiempos.append(float(m.group(1)))
            m2 = re.search(r"time[=<](\d+)", linea)
            if m2:
                tiempos.append(float(m2.group(1)))

        recibidos = len(tiempos)
        perdida = round(((paquetes - recibidos) / paquetes) * 100, 2)

        if not tiempos:
            return None

        promedio = statistics.mean(tiempos)
        minimo = min(tiempos)
        maximo = max(tiempos)
        jitter = 0

        if len(tiempos) > 1:
            diferencias = []
            for i in range(1, len(tiempos)):
                diferencias.append(abs(tiempos[i] - tiempos[i - 1]))
            jitter = statistics.mean(diferencias)

        return {
            "promedio": promedio,
            "minimo": minimo,
            "maximo": maximo,
            "jitter": jitter,
            "perdida": perdida
        }
    except:
        return None


# ==========================================================
# DISPOSITIVOS RED
# ==========================================================

def obtener_dispositivos():
    dispositivos = []
    try:
        salida = subprocess.check_output(
            "arp -a",
            shell=True,
            text=True,
            encoding="utf-8",
            errors="ignore"
        )

        patron = r"(\d+\.\d+\.\d+\.\d+)\s+([a-fA-F0-9\-]+)"
        encontrados = re.findall(patron, salida)
        ips_vistas = set()

        for ip, mac in encontrados:
            if ip in ips_vistas:
                continue
            ips_vistas.add(ip)

            try:
                nombre = socket.gethostbyaddr(ip)[0]
            except:
                nombre = "Desconocido"

            dispositivos.append({
                "ip": ip,
                "mac": mac,
                "nombre": nombre
            })
    except:
        pass
    return dispositivos


# ==========================================================
# PUNTUACIÓN Y CLASIFICACIÓN
# ==========================================================

def calcular_puntaje(ping, jitter, perdida, senal):
    puntaje = 100
    if ping > 20:
        puntaje -= min((ping - 20) * 0.6, 30)
    if jitter > 5:
        puntaje -= min((jitter - 5) * 1.0, 20)
    puntaje -= min(perdida * 15, 30)
    if senal < 80:
        puntaje -= min((80 - senal) * 0.5, 20)
    return round(max(0, puntaje))


def clasificar(puntaje):
    if puntaje >= 90: return "EXCELENTE"
    if puntaje >= 80: return "MUY BUENA"
    if puntaje >= 70: return "BUENA"
    if puntaje >= 60: return "ACEPTABLE"
    if puntaje >= 40: return "DEFICIENTE"
    return "CRÍTICA"


def diagnostico(ping, jitter, perdida, senal):
    print("\n===== DIAGNÓSTICO =====")
    print("Gaming competitivo:", "APTO" if ping < 25 and jitter < 5 and perdida == 0 else "NO ÓPTIMO")
    print("Videollamadas:", "APTO" if ping < 60 else "PROBLEMAS POSIBLES")
    print("Streaming 4K:", "APTO" if perdida < 1 else "POSIBLES CORTES")
    
    if senal >= 70: print("Cobertura WiFi: EXCELENTE")
    elif senal >= 50: print("Cobertura WiFi: BUENA")
    else: print("Cobertura WiFi: DÉBIL")


# ==========================================================
# MAIN
# ==========================================================

print("=" * 70)
print("ANALIZADOR Y OPTIMIZADOR PROFESIONAL DE RED WIFI")
print("=" * 70)
print("\nFecha:", datetime.now())

# ----------------------------------------------------------
print("\nINFORMACIÓN DEL EQUIPO\n")
info = obtener_info_sistema()
for clave, valor in info.items():
    print(f"{clave}: {valor}")

# ----------------------------------------------------------
print("\nINFORMACIÓN WIFI\n")
wifi = obtener_wifi()
if wifi:
    print("SSID:", wifi["ssid"])
    print("Señal:", str(wifi["senal"]) + "%")
    print("Radio:", wifi["radio"])
    print("Canal:", wifi["canal"])
    print("RX:", wifi["rx"], "Mbps")
    print("TX:", wifi["tx"], "Mbps")
else:
    print("No se detectó interfaz WiFi.")

# ----------------------------------------------------------
print("\nANALIZANDO LATENCIA...\n")
resultado_ping = analizar_ping()

if resultado_ping:
    print("Ping promedio :", round(resultado_ping["promedio"], 2), "ms")
    print("Ping mínimo   :", resultado_ping["minimo"], "ms")
    print("Ping máximo   :", resultado_ping["maximo"], "ms")
    print("Jitter        :", round(resultado_ping["jitter"], 2), "ms")
    print("Pérdida       :", resultado_ping["perdida"], "%")

    senal = wifi["senal"] if wifi else 50
    puntaje = calcular_puntaje(resultado_ping["promedio"], resultado_ping["jitter"], resultado_ping["perdida"], senal)
    estado = clasificar(puntaje)

    print("\n" + "=" * 70)
    print("CALIFICACIÓN GLOBAL")
    print("=" * 70)
    print(f"PUNTAJE: {puntaje}/100")
    print(f"ESTADO : {estado}")

    diagnostico(resultado_ping["promedio"], resultado_ping["jitter"], resultado_ping["perdida"], senal)

# ----------------------------------------------------------
print("\n" + "=" * 70)
print("DISPOSITIVOS DETECTADOS")
print("=" * 70)
equipos = obtener_dispositivos()
if equipos:
    for i, equipo in enumerate(equipos, start=1):
        print(f"\nDispositivo #{i} -> IP: {equipo['ip']} | MAC: {equipo['mac']} | Nombre: {equipo['nombre']}")
else:
    print("No se encontraron dispositivos.")

# ----------------------------------------------------------
# EJECUCIÓN DE LA NUEVA OPTIMIZACIÓN
# ----------------------------------------------------------
optimizar_red()

print("\n" + "=" * 70)
print("ANÁLISIS Y OPTIMIZACIÓN FINALIZADOS")
print("=" * 70)