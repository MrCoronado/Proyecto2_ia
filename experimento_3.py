"""
Experimento 3: tres PNJ (minimax, voraz y al azar) contra dos personas
simuladas (al azar y voraz), 1000 partidas por combinación, en las dos
opciones del proyecto (la cripta y el puente).

Uso:
    python experimento_3.py              # 1000 partidas por combinación, semilla 2026
    python experimento_3.py 1000 7       # cantidad de partidas y semilla

Los resultados se cuentan desde el punto de vista del PNJ:
victoria = gana el PNJ, derrota = gana la persona.

Además de las partidas simuladas, se calcula el promedio EXACTO que darían
infinitas partidas (columna "Esperado"), para comprobar que lo simulado es
correcto y no casualidad de la semilla.
"""

import random
import sys
import time
from fractions import Fraction

from cripta import Cripta
from juego import PNJ
from jugadores import politica_azar, politica_voraz, puntaje_cripta, puntaje_puente
from minimax import politica_minimax
from puente import Puente
from simulacion import jugar, semilla

TIPOS_PNJ = ["Minimax", "Voraz", "Al azar"]
TIPOS_PERSONA = ["Al azar", "Voraz"]


def crear_politica(tipo, puntaje, rng_agentes, minimax):
    """Devuelve el jugador de un tipo: Minimax usa la memoria compartida, Voraz usa el puntaje
    del juego y Al azar usa su generador propio. tipo de jugador, política, fábrica.
    """
    if tipo == "Minimax":
        return minimax
    if tipo == "Voraz":
        return politica_voraz(puntaje)
    return politica_azar(rng_agentes)


def valor_esperado(juego, tipo_pnj, tipo_persona, minimax, voraz):
    """Calcula el promedio exacto que darían infinitas partidas, sin simular.

    Recorre el árbol como minimax, pero en vez de elegir el máximo o el mínimo sigue lo que
    escoge cada jugador: minimax y voraz una sola acción; al azar, cada una con probabilidad 1/n.
    valor esperado, promedio exacto, memoria.
    """
    memoria = {}

    def valor(s):
        """Valor exacto de un estado, guardado en memoria para no repetir cálculos."""
        if s in memoria:
            return memoria[s]
        if juego.es_final(s):
            v = Fraction(juego.utilidad(s))
        else:
            tipo = tipo_pnj if juego.jugador(s) == PNJ else tipo_persona
            if tipo == "Minimax":
                acciones = [minimax(juego, s)]
            elif tipo == "Voraz":
                acciones = [voraz(juego, s)]
            else:
                acciones = juego.acciones(s)
            total = 0
            for a in acciones:
                total += sum(p * valor(nuevo) for p, nuevo in juego.resultados(s, a))
            v = total / len(acciones)
        memoria[s] = v
        return v

    return valor(juego.estado_inicial())


def experimento_3(juego, nombre, puntaje, partidas=1000, valor_semilla=2026):
    """Juega las 6 combinaciones de PNJ contra persona, con las partidas indicadas en cada una.

    Imprime victorias, empates, derrotas, promedio simulado y el promedio exacto. Devuelve la
    tabla como lista de tuplas. combinaciones, promedio simulado, promedio esperado, semilla.
    """
    print("=" * 82)
    print(f"EXPERIMENTO 3 - {nombre}: {partidas} partidas por combinación "
          f"(semilla {valor_semilla})")
    print("=" * 82)
    print(f"{'PNJ':<9} {'Persona':<9} {'Victorias':>13} {'Empates':>13} "
          f"{'Derrotas':>13} {'Promedio':>9} {'Esperado':>9}")

    minimax = politica_minimax()        # una sola memoria por juego: solo acelera
    voraz = politica_voraz(puntaje)
    tabla = []
    inicio = time.perf_counter()
    for tipo_pnj in TIPOS_PNJ:
        for tipo_persona in TIPOS_PERSONA:
            # Cada combinación arranca con las mismas semillas: se puede repetir sola.
            rng_dados = semilla(valor_semilla)
            rng_agentes = random.Random(valor_semilla + 1)   # aparte de los dados
            pnj = crear_politica(tipo_pnj, puntaje, rng_agentes, minimax)
            persona = crear_politica(tipo_persona, puntaje, rng_agentes, minimax)

            cuenta = {1: 0, 0: 0, -1: 0}
            for _ in range(partidas):
                cuenta[jugar(juego, pnj, persona, rng_dados)] += 1
            promedio = (cuenta[1] - cuenta[-1]) / partidas
            esperado = valor_esperado(juego, tipo_pnj, tipo_persona, minimax, voraz)

            print(f"{tipo_pnj:<9} {tipo_persona:<9} "
                  f"{cuenta[1]:>5} ({cuenta[1] / partidas:>5.1%}) "
                  f"{cuenta[0]:>5} ({cuenta[0] / partidas:>5.1%}) "
                  f"{cuenta[-1]:>5} ({cuenta[-1] / partidas:>5.1%}) "
                  f"{promedio:>+9.3f} {float(esperado):>+9.3f}")
            tabla.append((tipo_pnj, tipo_persona, cuenta[1], cuenta[0], cuenta[-1], esperado))
    print(f"({time.perf_counter() - inicio:.1f} s)\n")
    return tabla


if __name__ == "__main__":
    # punto de entrada: lee partidas y semilla, y corre el experimento en la cripta y en el puente
    partidas = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    valor_semilla = int(sys.argv[2]) if len(sys.argv) > 2 else 2026
    experimento_3(Cripta(), "La cripta del nigromante", puntaje_cripta, partidas, valor_semilla)
    experimento_3(Puente(), "Emboscada en el puente", puntaje_puente, partidas, valor_semilla)
