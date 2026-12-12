"""
Opción 2: Emboscada en el puente (lógica del juego, sin IA ni interfaz).

Puente de 3 filas y 5 columnas. La exploradora (PERSONA, 7 PV) empieza en la
fila 2, columna 1, y quiere llegar a la columna 5 (la salida). El capitán
goblin (PNJ, 4 PV) empieza en la fila 2, columna 4, y quiere impedirlo.
Son 6 turnos alternados y empieza la persona.

Esta clase cumple la misma interfaz que cripta.py:
    estado_inicial(), jugador(s), acciones(s), resultados(s, a),
    es_final(s), utilidad(s)
y además dado(s, a), aplicar(s, a, tirada) y mostrar(s) para la consola.
"""

from collections import namedtuple
from fractions import Fraction

from juego import PNJ, PERSONA, agrupar

FILAS = 3
COLUMNAS = 5
SALIDA = 5              # columna de salida
PV_EXPLORADORA = 7
PV_GOBLIN = 4
TURNOS = 6

# El estado es inmutable (namedtuple) para poder compararlo y usarlo en
# diccionarios: así se juntan las ramas del dado que dan el mismo estado.
Estado = namedtuple("Estado", [
    "turno",            # turnos ya jugados (0..6). Par: le toca a la persona
    "exploradora",      # posición (fila, columna) de la exploradora
    "goblin",           # posición (fila, columna) del capitán goblin
    "pv_exploradora",   # 0..7
    "pv_goblin",        # 0..4
])

# Moverse se divide en 4 acciones, una por dirección, en el orden en que las
# nombra el enunciado: arriba, abajo, izquierda, derecha. (fila, columna)
DIRECCIONES = {
    "Moverse arriba": (-1, 0),
    "Moverse abajo": (1, 0),
    "Moverse izquierda": (0, -1),
    "Moverse derecha": (0, 1),
}

# Caras del dado que usa cada acción. Las que no aparecen no lanzan dado.
DADO = {
    "Correr": 6,            # d6: 3 o más avanza 2; si no, avanza 1
    "Atacar de cerca": 4,   # daño d4
    "Disparar": 6,          # d6: 4 o más, 2 de daño
}


def distancia(a, b):
    """Distancia entre dos casillas: diferencia de filas más diferencia de columnas.

    Decide si se puede atacar de cerca (distancia 1) o disparar (distancia 2 o 3).
    distancia, casillas, cerca, disparo.
    """
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def en_puente(fila, columna):
    """Dice si una casilla (fila, columna) existe en el tablero de 3 filas y 5 columnas.

    tablero, límites, fuera del puente.
    """
    return 1 <= fila <= FILAS and 1 <= columna <= COLUMNAS


class Puente:
    """Reglas de la emboscada: la exploradora quiere cruzar y el goblin impedirlo.

    Implementa la interfaz de juego.py. puente, exploradora, goblin, interfaz.
    """

    def estado_inicial(self):
        """Crea el estado de partida: exploradora en (2, 1), goblin en (2, 4), 7 y 4 PV, turno 0.

        estado inicial, posiciones, PV.
        """
        return Estado(0, (2, 1), (2, 4), PV_EXPLORADORA, PV_GOBLIN)

    def jugador(self, s):
        """Dice quién juega: turno par le toca a la exploradora (PERSONA), impar al goblin (PNJ).

        turno, PERSONA, PNJ.
        """
        return PERSONA if s.turno % 2 == 0 else PNJ

    def acciones(self, s):
        """Lista las jugadas legales del jugador de turno, en el orden de la tabla.

        Moverse en cada dirección si la casilla es del puente y está libre (el goblin no entra
        a la columna 5). Correr solo para la exploradora con 2 casillas libres a la derecha.
        Atacar de cerca si la distancia es 1, Disparar si es 2 o 3; Esperar siempre.
        acciones legales, casilla libre, distancia, desempate.
        """
        persona = self.jugador(s) == PERSONA
        yo, rival = (s.exploradora, s.goblin) if persona else (s.goblin, s.exploradora)
        legales = []

        for accion, (df, dc) in DIRECCIONES.items():
            destino = (yo[0] + df, yo[1] + dc)
            if not en_puente(*destino) or destino == rival:
                continue                    # fuera del puente u ocupada por el rival
            if not persona and destino[1] == SALIDA:
                continue                    # el goblin no puede entrar a la columna 5
            legales.append(accion)

        if persona:
            # Las 2 casillas a su derecha deben existir y estar libres.
            una, dos = (yo[0], yo[1] + 1), (yo[0], yo[1] + 2)
            if en_puente(*dos) and rival != una and rival != dos:
                legales.append("Correr")

        d = distancia(yo, rival)
        if d == 1:
            legales.append("Atacar de cerca")
        if d == 2 or d == 3:
            legales.append("Disparar")
        legales.append("Esperar")
        return legales

    def dado(self, s, accion):
        """Dice qué dado lanza una acción (número de caras) o None si no lanza.

        Moverse y Esperar no tienen dado, así que DADO.get devuelve None.
        dado, caras, None.
        """
        return DADO.get(accion)

    def aplicar(self, s, accion, tirada=None):
        """Devuelve el estado nuevo tras la acción con la tirada ya conocida.

        Mueve la casilla o aplica el daño (los PV no bajan de 0); Esperar no cambia nada.
        Al final guarda la exploradora y el goblin en el orden de Estado.
        estado nuevo, movimiento, daño.
        """
        persona = self.jugador(s) == PERSONA
        # "yo" es quien actúa y "rival" el otro; al final se vuelve a armar el estado.
        yo, rival = (s.exploradora, s.goblin) if persona else (s.goblin, s.exploradora)
        rival_pv = s.pv_goblin if persona else s.pv_exploradora

        if accion in DIRECCIONES:
            df, dc = DIRECCIONES[accion]
            yo = (yo[0] + df, yo[1] + dc)
        elif accion == "Correr":
            avance = 2 if tirada >= 3 else 1
            yo = (yo[0], yo[1] + avance)
        elif accion == "Atacar de cerca":
            rival_pv = max(0, rival_pv - tirada)        # los PV no bajan de 0
        elif accion == "Disparar":
            if tirada >= 4:
                rival_pv = max(0, rival_pv - 2)
        elif accion == "Esperar":
            pass                                        # no hace nada
        else:
            raise ValueError(f"Acción desconocida: {accion}")

        if persona:
            return Estado(s.turno + 1, yo, rival, s.pv_exploradora, rival_pv)
        return Estado(s.turno + 1, rival, yo, rival_pv, s.pv_goblin)

    def resultados(self, s, accion):
        """Devuelve las consecuencias de una acción con probabilidades exactas, usando agrupar().

        Correr queda en dos ramas: avanza 2 con probabilidad 4/6 y avanza 1 con 2/6.
        nodo de azar, ramas agrupadas, Fraction.
        """
        caras = self.dado(s, accion)
        if caras is None:
            return [(Fraction(1), self.aplicar(s, accion))]
        return agrupar([(Fraction(1, caras), self.aplicar(s, accion, tirada))
                        for tirada in range(1, caras + 1)])

    def es_final(self, s):
        """Dice si la partida terminó: la exploradora llegó a la salida o murió, el goblin cayó
        o se jugaron los 6 turnos. final, salida, turnos.
        """
        return (s.exploradora[1] == SALIDA or s.pv_exploradora == 0
                or s.pv_goblin == 0 or s.turno == TURNOS)

    def utilidad(self, s):
        """Dice quién ganó, desde el PNJ: +1 gana el goblin, -1 gana la exploradora.

        No hay empates: si se acaban los turnos sin cruzar, gana el goblin.
        utilidad, sin empates.
        """
        if s.exploradora[1] == SALIDA:
            return -1       # la exploradora cruzó el puente
        if s.pv_goblin == 0:
            return -1       # la exploradora derrotó al goblin
        return 1            # la exploradora cayó o pasaron los 6 turnos sin cruzar

    def mostrar(self, s):
        """Dibuja el puente en texto: E para la exploradora, G para el goblin, con turno y PV arriba.

        consola, dibujo, tablero.
        """
        lineas = [f"Turno {s.turno + 1}/{TURNOS} | Exploradora (E) {s.pv_exploradora} PV | "
                  f"Capitán goblin (G) {s.pv_goblin} PV",
                  "         1  2  3  4  5 (salida)"]
        for fila in range(1, FILAS + 1):
            celdas = []
            for columna in range(1, COLUMNAS + 1):
                if (fila, columna) == s.exploradora:
                    celdas.append("E")
                elif (fila, columna) == s.goblin:
                    celdas.append("G")
                else:
                    celdas.append(".")
            lineas.append(f"  fila {fila}  " + "  ".join(celdas))
        return "\n".join(lineas)
