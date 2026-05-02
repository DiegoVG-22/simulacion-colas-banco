# Simulacion de sistema de colas (M/M/c)
# 27. Sistema de atención a clientes en sucursales bancarias con cajeros automaticos combinados (Modelo M/𝑀/1 y 𝑀/𝑀/𝑐)
# Sucursal bancaria con cajeros humanos y automaticos
import random

# CONFIGURACION DEL SISTEMA
TIEMPO_TOTAL = 480  # minutos (8 horas)

# Probabilidades
PROB_SIMPLE = 0.7
PROB_USA_ATM = 0.5

# Llegadas
LAMBDA_NORMAL = 0.2
LAMBDA_PICO = 0.5

# Servicios
SERVICIO_HUMANO = (4, 10)
SERVICIO_ATM = (1, 4)

CAJEROS_ATM = 3

# FUNCIONES
def es_hora_pico(t):
    return 120 <= t <= 240

def cajeros_humanos_activos(t):
    if es_hora_pico(t):
        return 4
    elif t < 120:
        return 2
    else:
        return 3

# VARIABLES
fila_humanos = []
fila_atm = []

cajeros_humanos = []
cajeros_atm = [0] * CAJEROS_ATM

esperas_humanos = []
esperas_atm = []

atendidos_humanos = 0
atendidos_atm = 0

# Para P0
tiempo_vacio_h = 0
tiempo_vacio_atm = 0

# SIMULACION
for t in range(TIEMPO_TOTAL):

    activos = cajeros_humanos_activos(t)

    while len(cajeros_humanos) < activos:
        cajeros_humanos.append(0)
    while len(cajeros_humanos) > activos:
        cajeros_humanos.pop()

    lambda_actual = LAMBDA_PICO if es_hora_pico(t) else LAMBDA_NORMAL

    # Llegadas
    if random.random() < lambda_actual:
        if random.random() < PROB_SIMPLE:
            if random.random() < PROB_USA_ATM:
                fila_atm.append(t)
            else:
                fila_humanos.append(t)
        else:
            fila_humanos.append(t)

    # Humanos
    for i in range(len(cajeros_humanos)):
        if cajeros_humanos[i] == 0:
            if fila_humanos:
                llegada = fila_humanos.pop(0)
                espera = t - llegada
                esperas_humanos.append(espera)

                cajeros_humanos[i] = random.randint(*SERVICIO_HUMANO)
                atendidos_humanos += 1
        else:
            cajeros_humanos[i] -= 1

    # ATM
    for i in range(len(cajeros_atm)):
        if cajeros_atm[i] == 0:
            if fila_atm:
                llegada = fila_atm.pop(0)
                espera = t - llegada
                esperas_atm.append(espera)

                cajeros_atm[i] = random.randint(*SERVICIO_ATM)
                atendidos_atm += 1
        else:
            cajeros_atm[i] -= 1

    # Sistema vacio (P0)
    if len(fila_humanos) == 0 and all(c == 0 for c in cajeros_humanos):
        tiempo_vacio_h += 1

    if len(fila_atm) == 0 and all(c == 0 for c in cajeros_atm):
        tiempo_vacio_atm += 1

# RESULTADOS BASICOS
def calcular_metricas(nombre, esperas, atendidos, fila_restante):
    if esperas:
        promedio = sum(esperas) / len(esperas)
        maximo = max(esperas)
    else:
        promedio = 0
        maximo = 0

    print(f"\n--- {nombre} ---")
    print("Clientes atendidos:", atendidos)
    print("Tiempo promedio de espera:", round(promedio, 2))
    print("Tiempo maximo de espera:", maximo)
    print("Clientes en fila al final:", fila_restante)

calcular_metricas("Cajeros Humanos", esperas_humanos, atendidos_humanos, len(fila_humanos))
calcular_metricas("Cajeros Automaticos", esperas_atm, atendidos_atm, len(fila_atm))

# METRICAS FORMALES
def metricas_formales(nombre, esperas, atendidos, servicio_rango):

    if atendidos > 0:
        lambda_aprox = atendidos / TIEMPO_TOTAL
        Wq = sum(esperas) / len(esperas) if esperas else 0
        servicio_prom = sum(servicio_rango) / 2
        Ws = Wq + servicio_prom

        Lq = lambda_aprox * Wq
        Ls = lambda_aprox * Ws

    else:
        lambda_aprox = Wq = Ws = Lq = Ls = 0

    print(f"\n=== METRICAS FORMALES: {nombre} ===")
    print(f"λ (llegadas/min): {round(lambda_aprox,3)}")
    print(f"Wq (tiempo en cola): {round(Wq,2)}")
    print(f"Ws (tiempo en sistema): {round(Ws,2)}")
    print(f"Lq (clientes en cola): {round(Lq,2)}")
    print(f"Ls (clientes en sistema): {round(Ls,2)}")

metricas_formales("Cajeros Humanos", esperas_humanos, atendidos_humanos, SERVICIO_HUMANO)
metricas_formales("Cajeros Automaticos", esperas_atm, atendidos_atm, SERVICIO_ATM)

# P0 FINAL
P0_h = tiempo_vacio_h / TIEMPO_TOTAL
P0_atm = tiempo_vacio_atm / TIEMPO_TOTAL

print("\n=== PROBABILIDAD SISTEMA VACiO (P0) ===")
print(f"P0 Humanos (prob. sistema vacio): {round(P0_h,3)}")
print(f"P0 ATM (prob. sistema vacio): {round(P0_atm,3)}")