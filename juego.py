
"""Base común de los juegos. Define los métodos que todo juego debe tener, para que el motor
(minimax.py y simulacion.py) funcione igual con la cripta, el puente o cualquier otro juego.
"""

from fractions import Fraction

PNJ = "PNJ"
PERSONA = "PERSONA"


class Juego:
    """Plantilla (interfaz) de un juego por turnos con azar.

    Los juegos concretos (cripta.py, puente.py) cumplen estos métodos. El motor solo los usa
    y nunca mira por dentro del estado. Por eso el estado debe ser una tupla inmutable que
    incluya el turno: se guarda como clave en la memoria, y el mismo tablero con otro turno
    tiene otro futuro.
    NOTA: este archivo no verifica la inmutabilidad; eso depende de cada juego.
    interfaz, estado, turno, inmutable, memoria.
    """

    def estado_inicial(self):
        """Devuelve el estado de la partida antes de la primera jugada.

        Lo usan simulacion.jugar (para empezar la partida) y experimento_1.
        estado inicial, punto de partida.
        """
        raise NotImplementedError

    def jugador(self, estado):
        """Dice a quién le toca jugar en ese estado: PNJ o PERSONA.

        Si le toca al PNJ el nodo es MAX (busca el mayor valor); si le toca a la persona, MIN
        (busca el menor). Así minimax sabe qué elegir en cada nodo. MAX, MIN, turno.
        """
        raise NotImplementedError

    def acciones(self, estado):
        """Lista las jugadas legales en ese estado, en el orden de la tabla del enunciado.

        Ese orden sirve de desempate: si dos jugadas valen igual, gana la primera de la lista.
        acciones legales, desempate.
        """
        raise NotImplementedError

    def resultados(self, estado, accion):
        """Devuelve las consecuencias de una acción como pares (probabilidad, estado_nuevo).

        Es el nodo de azar: lo que puede pasar al tirar el dado. Sin dado devuelve un solo par
        con probabilidad 1. Se usa Fraction para que las probabilidades sumen exactamente 1.
        nodo de azar, dado, Fraction, probabilidad exacta.
        """
        raise NotImplementedError

    def es_final(self, estado):
        """Dice si la partida ya terminó en ese estado.

        Los estados finales son las hojas del árbol: ahí el algoritmo deja de bajar y usa utilidad().
        hoja, estado final.
        """
        raise NotImplementedError

    def utilidad(self, estado):
        """Dice quién ganó en un estado final: +1 gana el PNJ, -1 gana la persona, 0 empate.

        Solo se llama en estados finales. Ese número sube por el árbol hasta la decisión.
        utilidad, valor de las hojas.
        """
        raise NotImplementedError


def agrupar(pares):
    """Junta las ramas que dejan el MISMO estado, sumando sus probabilidades.

    Ejemplo: en un d6 «4 o más» salen 4, 5 o 6, que dejan el mismo estado; queda UNA rama
    con probabilidad 3/6 = 1/2. Lo usa puente.py en resultados(). Conserva el orden de aparición.
    ramas agrupadas, probabilidad total.
    """
    juntos = {}
    for probabilidad, estado in pares:
        juntos[estado] = juntos.get(estado, Fraction(0)) + probabilidad
    return [(p, estado) for estado, p in juntos.items()]