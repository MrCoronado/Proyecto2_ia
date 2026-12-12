
"""Algoritmo minimax con nodos de azar (expectiminimax) y memoria por estado.

Recorre el árbol de la partida hasta los estados finales, sin límite de profundidad ni
función de evaluación, y devuelve valores exactos (Fraction). minimax,
expectiminimax, memoria, Fraction.
"""

import time
from dataclasses import dataclass
from fractions import Fraction

from juego import PNJ


@dataclass
class Decision:
    """Resultado de decidir una jugada; lo devuelve evaluar_acciones.

    nodos: todos los nodos del árbol completo (raíz, MAX/MIN, azar y finales), como si no
    hubiera memoria. nodos_unicos: estados nuevos guardados en la memoria durante esta
    decisión (la raíz no cuenta, porque no se guarda). tiempo: segundos.
    nodos, nodos únicos, tiempo.
    """

    accion: str          # acción elegida (la primera en caso de empate)
    valor: Fraction      # valor del nodo = valor de la acción elegida
    valores: dict        # acción -> valor, en el orden de la tabla
    nodos: int           # nodos del árbol completo (MAX, MIN, azar y finales)
    nodos_unicos: int    # estados distintos que hubo que calcular de verdad
    tiempo: float        # segundos


def _valor_estado(juego, estado, memoria):
    """Calcula V(s), el valor de un estado, y cuántos nodos hay debajo; devuelve (valor, nodos).

    Si s es final, V(s) es su utilidad. Si no, MAX toma el mayor valor de sus acciones y MIN
    el menor. Cada resultado se guarda en la memoria para no recalcular un estado repetido.
    recursión, memoria, MAX, MIN.
    """
    if estado in memoria:
        return memoria[estado]
    if juego.es_final(estado):
        resultado = (Fraction(juego.utilidad(estado)), 1)
    else:
        acciones = juego.acciones(estado)
        if not acciones:
            raise ValueError(f"Estado no final sin acciones legales: {estado}")
        maximiza = juego.jugador(estado) == PNJ
        mejor, nodos = None, 1                      # 1 = este nodo MAX o MIN
        for accion in acciones:
            valor, n = _valor_accion(juego, estado, accion, memoria)
            nodos += n
            # estricto (> o <): en empate se queda la primera acción
            if mejor is None or (valor > mejor if maximiza else valor < mejor):
                mejor = valor
        resultado = (mejor, nodos)
    memoria[estado] = resultado
    return resultado


def _valor_accion(juego, estado, accion, memoria):
    """Nodo de azar de una acción: calcula el valor esperado, suma de P(r) * V(s') sobre las ramas.

    Sin dado hay una sola rama con probabilidad 1. Devuelve (valor, nodos), contando este
    nodo de azar y los de sus ramas. valor esperado, nodo de azar.
    """
    total, nodos = Fraction(0), 1                   # 1 = este nodo de azar
    for probabilidad, hijo in juego.resultados(estado, accion):
        valor, n = _valor_estado(juego, hijo, memoria)
        total += probabilidad * valor
        nodos += n
    return total, nodos


def valor_estado(juego, estado, memoria=None):
    """Devuelve solo el valor V(s) de un estado, desde el punto de vista del PNJ.

    Es un atajo: hoy ningún otro archivo lo llama; el resto del proyecto usa evaluar_acciones.
    valor de un estado.
    """
    memoria = {} if memoria is None else memoria
    return _valor_estado(juego, estado, memoria)[0]


def evaluar_acciones(juego, estado, memoria=None):
    """Decide la jugada de quien le toca: calcula el valor de cada acción y elige una.

    El PNJ (MAX) elige la de mayor valor y la persona (MIN) la de menor; en empate gana la
    primera de la tabla. Sin memoria cada llamada parte de cero; con memoria compartida baja
    el tiempo, y nodos sigue contando el árbol completo. decisión, MAX, MIN, desempate.
    """
    memoria = {} if memoria is None else memoria
    inicio, antes = time.perf_counter(), len(memoria)
    maximiza = juego.jugador(estado) == PNJ
    valores, nodos, elegida = {}, 1, None
    for accion in juego.acciones(estado):
        valor, n = _valor_accion(juego, estado, accion, memoria)
        valores[accion] = valor
        nodos += n
        if elegida is None or (valor > valores[elegida] if maximiza
                               else valor < valores[elegida]):
            elegida = accion
    # nodos_unicos = estados nuevos que se guardaron en la memoria durante esta llamada
    return Decision(elegida, valores[elegida], valores, nodos,
                    len(memoria) - antes, time.perf_counter() - inicio)


def politica_minimax(memoria=None):
    """Crea un jugador minimax para simular partidas.

    Devuelve una función politica(juego, estado) -> acción, que llama a evaluar_acciones.
    La memoria solo debe compartirse entre partidas del MISMO juego, porque sus claves son
    estados y dos juegos distintos podrían tener estados iguales. política, memoria compartida.
    """
    memoria = {} if memoria is None else memoria

    def politica(juego, estado):
        return evaluar_acciones(juego, estado, memoria).accion
    return politica