
import time
from dataclasses import dataclass
from fractions import Fraction

from juego import PNJ


@dataclass
class Decision:
    accion: str          # acción elegida (la primera en caso de empate)
    valor: Fraction      # valor del nodo = valor de la acción elegida
    valores: dict        # acción -> valor, en el orden de la tabla
    nodos: int           # nodos del árbol completo (MAX, MIN, azar y finales)
    nodos_unicos: int    # estados distintos que hubo que calcular de verdad
    tiempo: float        # segundos


def _valor_estado(juego, estado, memoria):
    """V(s) y tamaño del subárbol completo debajo de s. Devuelve (valor, nodos)."""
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
            if mejor is None or (valor > mejor if maximiza else valor < mejor):
                mejor = valor
        resultado = (mejor, nodos)
    memoria[estado] = resultado
    return resultado


def _valor_accion(juego, estado, accion, memoria):
    """Nodo de azar de una acción: suma de P(r) * V(s'). Devuelve (valor, nodos)."""
    total, nodos = Fraction(0), 1                   # 1 = este nodo de azar
    for probabilidad, hijo in juego.resultados(estado, accion):
        valor, n = _valor_estado(juego, hijo, memoria)
        total += probabilidad * valor
        nodos += n
    return total, nodos


def valor_estado(juego, estado, memoria=None):
    """Valor V(s) de un estado, desde el punto de vista del PNJ."""
    memoria = {} if memoria is None else memoria
    return _valor_estado(juego, estado, memoria)[0]


def evaluar_acciones(juego, estado, memoria=None):
    """Valor de cada acción posible del jugador al que le toca y cuál elige.

    - Si juega el PNJ (MAX) elige el mayor valor.
    - Si juega la persona (MIN) elige el menor valor.
    - En empate se queda con la primera acción según el orden de las tablas.

    Sin `memoria`, cada llamada parte de cero: `nodos` y `tiempo` son los de
    esa decisión sola. Con una memoria compartida (experimentos con miles de
    partidas) `nodos` sigue siendo el del árbol completo, pero el tiempo baja.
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
    return Decision(elegida, valores[elegida], valores, nodos,
                    len(memoria) - antes, time.perf_counter() - inicio)


def politica_minimax(memoria=None):
    """Jugador minimax listo para simular: politica(juego, estado) -> acción.
    La memoria solo debe compartirse entre partidas del MISMO juego."""
    memoria = {} if memoria is None else memoria

    def politica(juego, estado):
        return evaluar_acciones(juego, estado, memoria).accion
    return politica