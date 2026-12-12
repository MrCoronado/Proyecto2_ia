
"""Simulación de partidas completas. Juega turno a turno con las políticas que se le pasen,
y usa un generador de dados con semilla para que las partidas se puedan repetir.
simulación, semilla, política.
"""

import random

from juego import PNJ


def lanzar(pares, rng):
    """Sortea una rama del dado según sus probabilidades y devuelve el estado que sale.

    Toma un número entre 0 y 1 y recorre las ramas sumando probabilidades: se queda con la
    primera cuyo acumulado supera ese número. Aquí se usa float porque solo hay que sortear;
    Fraction se usa en minimax. sorteo, probabilidad acumulada, float.
    """
    sorteo, acumulado = rng.random(), 0.0
    for probabilidad, estado in pares:
        acumulado += float(probabilidad)
        if sorteo < acumulado:
            return estado
    return pares[-1][1]        # si la suma de floats queda un poco menor que 1, sale la última


def jugar(juego, politica_pnj, politica_persona, rng, observador=None):
    """Juega una partida completa desde el inicio hasta un final y devuelve la utilidad.

    En cada turno, la política de quien juega elige la acción, lanzar() decide el resultado
    del dado y el estado avanza. observador, si se pasa, solo mira (sirve para imprimir) y
    no cambia la partida. partida, turno, política, observador.
    """
    estado = juego.estado_inicial()
    # NOTA: no hay tope de turnos; si un juego nunca llega a un estado final, el bucle no termina.
    while not juego.es_final(estado):
        quien = juego.jugador(estado)
        politica = politica_pnj if quien == PNJ else politica_persona
        accion = politica(juego, estado)
        nuevo = lanzar(juego.resultados(estado, accion), rng)
        if observador:
            observador(estado, quien, accion, nuevo)
        estado = nuevo
    return juego.utilidad(estado)


def semilla(valor):
    """Crea un generador de números aleatorios con semilla fija, separado del random global.

    Con la misma semilla salen los mismos dados, así una partida o un experimento se repite
    igual. semilla, reproducible, generador.
    """
    return random.Random(valor)