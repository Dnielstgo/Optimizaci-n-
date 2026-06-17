import speedtest
import socket
import subprocess
import platform
from scapy.all import ARP, Ether, srp
from mac_vendor_lookup import MacLookup


# ==========================
# VELOCIDAD DE INTERNET
# ==========================

def medir_velocidad():
    print("Midiendo velocidad de Internet...\n")

    st = speedtest.Speedtest()

    descarga = st.download() / 1_000_000
    subida = st.upload() / 1_000_000
    ping = st.results.ping

    return descarga, subida, ping


def puntuar_conexion(descarga, subida, ping):
    puntuacion = 0

    # Descarga (40 pts)
    if descarga >= 100:
        puntuacion += 40
    elif descarga >= 50:
        puntuacion += 30
    elif descarga >= 20:
        puntuacion += 20
    else:
        puntuacion += 10

    # Subida (30 pts)
    if subida >= 20:
        puntuacion += 30
    elif subida >= 10:
        puntuacion += 20
    else:
        puntuacion += 10

    # Ping (30 pts)
    if ping <= 20:
        puntuacion += 30
    elif ping <= 50:
        puntuacion += 20
    else:
        puntuacion += 10

    return puntuacion


# ==========================
# RED LOCAL
# ==========================

def obtener_red_local():
    try:

        if platform.system() == "Windows":
            salida = subprocess.check_output(
                "ipconfig",
                text=True,
                encoding="utf-8",
                errors="ignore"
            )

            for linea in salida.splitlines():
                if "IPv4" in linea:
                    ip = linea.split(":")[-1].strip()
                    partes = ip.split(".")
                    return f"{partes[0]}.{partes[1]}.{partes[2]}.0/24"

    except:
        pass

    return "192.168.1.0/24"


def obtener_nombre(ip):
    try:
        return socket.gethostbyaddr(ip)[0]
    except:
        return "Desconocido"


def obtener_fabricante(mac):
    try:
        return MacLookup().lookup(mac)
    except:
        return "Desconocido"


def clasificar_dispositivo(fabricante):
    fabricante = fabricante.lower()

    if "apple" in fabricante:
        return "iPhone / Mac"

    if "samsung" in fabricante:
        return "Samsung"

    if "xiaomi" in fabricante:
        return "Xiaomi"

    if "huawei" in fabricante:
        return "Huawei"

    if "tp-link" in fabricante:
        return "Router TP-Link"

    if "dell" in fabricante:
        return "PC Dell"

    if "intel" in fabricante:
        return "PC"

    if "lenovo" in fabricante:
        return "PC Lenovo"

    if "asus" in fabricante:
        return "PC ASUS"

    if "hp" in fabricante:
        return "PC HP"

    return "Dispositivo desconocido"


def escanear_dispositivos(red):
    print("\nEscaneando dispositivos conectados...\n")

    arp = ARP(pdst=red)
    ether = Ether(dst="ff:ff:ff:ff:ff:ff")

    paquete = ether / arp

    resultado = srp(
        paquete,
        timeout=3,
        verbose=False
    )[0]

    dispositivos = []

    for _, recibido in resultado:

        ip = recibido.psrc
        mac = recibido.hwsrc

        nombre = obtener_nombre(ip)
        fabricante = obtener_fabricante(mac)
        tipo = clasificar_dispositivo(fabricante)

        dispositivos.append({
            "ip": ip,
            "mac": mac,
            "nombre": nombre,
            "fabricante": fabricante,
            "tipo": tipo
        })

    return dispositivos


# ==========================
# PROGRAMA PRINCIPAL
# ==========================

print("=" * 60)
print("ANALIZADOR DE RED WIFI")
print("=" * 60)

try:

    descarga, subida, ping = medir_velocidad()

    print("RESULTADOS DE INTERNET")
    print("-" * 60)
    print(f"Descarga : {descarga:.2f} Mbps")
    print(f"Subida   : {subida:.2f} Mbps")
    print(f"Ping     : {ping:.2f} ms")

    puntuacion = puntuar_conexion(
        descarga,
        subida,
        ping
    )

    print(f"\nPuntuación: {puntuacion}/100")

    if puntuacion >= 80:
        estado = "EXCELENTE"
    elif puntuacion >= 60:
        estado = "BUENA"
    elif puntuacion >= 40:
        estado = "REGULAR"
    else:
        estado = "DEFICIENTE"

    print(f"Estado: {estado}")

except Exception as e:
    print("No fue posible medir la velocidad.")
    print(e)

print("\n" + "=" * 60)

red = obtener_red_local()

print(f"Red detectada: {red}")

try:

    dispositivos = escanear_dispositivos(red)

    print(f"Dispositivos encontrados: {len(dispositivos)}")

    print("\n" + "=" * 60)

    for i, d in enumerate(dispositivos, start=1):

        print(f"\nDISPOSITIVO #{i}")
        print("-" * 30)
        print(f"IP          : {d['ip']}")
        print(f"MAC         : {d['mac']}")
        print(f"Nombre      : {d['nombre']}")
        print(f"Fabricante  : {d['fabricante']}")
        print(f"Tipo        : {d['tipo']}")

except Exception as e:
    print("Error al escanear la red:")
    print(e)

print("\nAnálisis finalizado.")