
import random

from juego import PNJ


def lanzar(pares, rng):
    """Sortea una rama de un nodo de azar según sus probabilidades."""
    sorteo, acumulado = rng.random(), 0.0
    for probabilidad, estado in pares:
        acumulado += float(probabilidad)
        if sorteo < acumulado:
            return estado
    return pares[-1][1]        # por redondeo del float, nunca debería faltar


def jugar(juego, politica_pnj, politica_persona, rng, observador=None):
    """Juega una partida completa y devuelve la utilidad (+1, 0, -1 para el PNJ).

    observador(estado, quien, accion, estado_nuevo), si se pasa, se llama en
    cada turno (sirve para imprimir la partida).
    """
    estado = juego.estado_inicial()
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
    """Generador de dados con semilla fija (para repetir una partida)."""
    return random.Random(valor)