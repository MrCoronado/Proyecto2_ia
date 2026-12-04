
from fractions import Fraction

PNJ = "PNJ"
PERSONA = "PERSONA"


class Juego:
    def estado_inicial(self):
        """Estado con el que empieza la partida."""
        raise NotImplementedError

    def jugador(self, estado):
        """A quién le toca: PNJ (nodo MAX) o PERSONA (nodo MIN)."""
        raise NotImplementedError

    def acciones(self, estado):
        """Acciones legales en este estado, en el orden de la tabla."""
        raise NotImplementedError

    def resultados(self, estado, accion):
        """Nodo de azar: lista de (probabilidad, estado_nuevo).
        Sin dado, devuelve un solo par (Fraction(1), estado_nuevo).
        Las probabilidades suman exactamente 1."""
        raise NotImplementedError

    def es_final(self, estado):
        """True si la partida terminó."""
        raise NotImplementedError

    def utilidad(self, estado):
        """+1 gana el PNJ, -1 gana la persona, 0 empate (solo estados finales)."""
        raise NotImplementedError


def agrupar(pares):
    """Junta las ramas que dejan el MISMO estado, sumando sus probabilidades.

    Ejemplo: en un d6 «4 o más» salen tres números (4, 5, 6) que dejan el mismo
    estado; con agrupar() quedan como UNA rama de probabilidad 3/6 = 1/2.
    Conserva el orden de aparición.
    """
    juntos = {}
    for probabilidad, estado in pares:
        juntos[estado] = juntos.get(estado, Fraction(0)) + probabilidad
    return [(p, estado) for estado, p in juntos.items()]