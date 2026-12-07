"""
Interfaz de consola: una persona (paladín) contra el PNJ (nigromante).

Uso:
    python consola.py              # semilla 0
    python consola.py --semilla 7  # misma semilla = mismos dados = partida repetible

Solo se encarga de mostrar y pedir datos: las reglas están en cripta.py y
la decisión del PNJ en minimax.py.
"""

import argparse
import random

from cripta import Cripta
from minimax import evaluar_acciones


def pedir_accion(acciones):
    """Muestra las acciones legales numeradas y lee una opción válida."""
    for i, a in enumerate(acciones, 1):
        print(f"  {i}. {a}")
    while True:
        opcion = input("Tu acción (número): ").strip()
        if opcion.isdigit() and 1 <= int(opcion) <= len(acciones):
            return acciones[int(opcion) - 1]
        print("Opción no válida, intenta de nuevo.")


def jugar(semilla):
    juego = Cripta()
    dados = random.Random(semilla)  # generador propio: la semilla fija todas las tiradas
    s = juego.estado_inicial()
    print(f"=== La cripta del nigromante (semilla {semilla}) ===")

    while not juego.es_final(s):
        print("\n" + juego.mostrar(s))
        acciones = juego.acciones(s)

        if juego.jugador(s) == "PERSONA":
            print("Tu turno (paladín):")
            accion = pedir_accion(acciones)
            print(f"Paladín usa {accion}.")
        else:
            d = evaluar_acciones(juego, s)
            accion, valores, nodos, segundos = d.accion, d.valores, d.nodos, d.tiempo
            print("Turno del nigromante (minimax):")
            for a in acciones:
                v = valores[a]
                print(f"  {a:<12} valor = {str(v):>8}  (≈ {float(v):+.4f})")
            print(f"  Elige: {accion} | nodos recorridos: {nodos} | tiempo: {segundos:.4f} s")

        caras = juego.dado(s, accion)
        tirada = dados.randint(1, caras) if caras else None
        print(f"  Dado d{caras}: sale {tirada}" if caras else "  (sin dado)")
        s = juego.aplicar(s, accion, tirada)

    print(f"\nFin: Paladín {s.pv_paladin} PV | Nigromante {s.pv_nigromante} PV")
    print({1: "Gana el nigromante (PNJ).", -1: "¡Gana el paladín (tú)!", 0: "Empate."}[juego.utilidad(s)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Paladín contra nigromante.")
    parser.add_argument("--semilla", type=int, default=0, help="semilla de los dados")
    jugar(parser.parse_args().semilla)
