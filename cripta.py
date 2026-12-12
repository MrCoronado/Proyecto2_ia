"""
Opción 1: La cripta del nigromante (lógica del juego, sin IA ni interfaz).

Duelo de 6 turnos: paladín (PERSONA, 12 PV) contra nigromante (PNJ, 11 PV).
Empieza la persona y los turnos se alternan.

Esta clase cumple la interfaz común que usa el motor minimax:
    estado_inicial(), jugador(s), acciones(s), resultados(s, a),
    es_final(s), utilidad(s)
y además ofrece dado(s, a) y aplicar(s, a, tirada) para que la consola
pueda lanzar el dado de verdad y mostrar qué salió.
"""

from collections import namedtuple
from fractions import Fraction

PV_PALADIN = 12
PV_NIGROMANTE = 11
TURNOS = 6
REDUCCION_ESCUDO = 3

# El estado es inmutable (namedtuple) para poder compararlo y usarlo en
# diccionarios: así se juntan las ramas del dado que dan el mismo estado.
Estado = namedtuple("Estado", [
    "turno",            # turnos ya jugados (0..6). Par: le toca a la persona
    "pv_paladin",       # 0..12
    "pv_nigromante",    # 0..11
    "escudo_paladin",   # True si el escudo del paladín está activo
    "escudo_nigromante",
    "pocion",           # True si el paladín aún puede usar la poción
    "drenar",           # True si el nigromante aún puede usar Drenar vida
])

# Acciones en el orden de la tabla del enunciado (sirve para desempatar).
ACCIONES_PALADIN = ["Espada", "Golpe sagrado", "Escudo", "Poción"]
ACCIONES_NIGROMANTE = ["Rayo", "Maldición", "Escudo", "Drenar vida"]

# Caras del dado que usa cada acción (None = no hay dado).
DADO = {
    "Espada": 4, "Rayo": 4,                 # daño d4
    "Golpe sagrado": 6, "Maldición": 6,     # d6: 4 o más -> 6 de daño
    "Poción": 4,                            # cura d4 + 2
    "Drenar vida": 4,                       # daño d4 y cura lo causado
    "Escudo": None,
}


class Cripta:
    """Reglas de la cripta: estados, acciones, dados, final y utilidad.

    Implementa la interfaz de juego.py, así que minimax y la simulación la usan sin cambios.
    cripta, paladín, nigromante, interfaz.
    """

    def estado_inicial(self):
        """Crea el estado de partida: turno 0, 12 y 11 PV, sin escudos, poción y Drenar disponibles.

        estado inicial, PV, usos de un solo uso.
        """
        return Estado(0, PV_PALADIN, PV_NIGROMANTE, False, False, True, True)

    def jugador(self, s):
        """Dice quién juega: turno par (0, 2, 4...) le toca a la persona, impar al PNJ.

        turno par, turno impar, PERSONA, PNJ.
        """
        return "PERSONA" if s.turno % 2 == 0 else "PNJ"

    def acciones(self, s):
        """Lista las acciones legales del jugador de turno, en el orden de la tabla.

        Espada y Golpe sagrado siempre están; Escudo solo si no está activo; Poción solo si no
        se ha usado. Para el nigromante: Rayo y Maldición, Escudo si no está activo y Drenar
        vida si no se ha usado. acciones legales, un solo uso, desempate.
        """
        if self.jugador(s) == "PERSONA":
            legales = ["Espada", "Golpe sagrado"]
            if not s.escudo_paladin:
                legales.append("Escudo")
            if s.pocion:
                legales.append("Poción")
        else:
            legales = ["Rayo", "Maldición"]
            if not s.escudo_nigromante:
                legales.append("Escudo")
            if s.drenar:
                legales.append("Drenar vida")
        return legales

    def dado(self, s, accion):
        """Dice qué dado lanza una acción (número de caras) o None si no lanza ninguno.

        La consola lo usa para tirar el dado de verdad. dado, caras, None.
        """
        return DADO[accion]

    def aplicar(self, s, accion, tirada=None):
        """Devuelve el estado nuevo tras hacer la acción con la tirada ya conocida.

        Calcula daño, curación y escudo, y pone los PV del rival en 0 como mínimo y la curación
        en 12 o 11 como máximo. Usa yo/rival para no repetir código entre los dos jugadores.
        estado nuevo, escudo, tope de PV, tirada.
        """
        persona = self.jugador(s) == "PERSONA"
        # "yo" es quien actúa y "rival" el otro; al final se vuelve a armar el estado.
        yo_pv, rival_pv = (s.pv_paladin, s.pv_nigromante) if persona else (s.pv_nigromante, s.pv_paladin)
        yo_esc, rival_esc = (s.escudo_paladin, s.escudo_nigromante) if persona else (s.escudo_nigromante, s.escudo_paladin)
        yo_max = PV_PALADIN if persona else PV_NIGROMANTE
        pocion, drenar = s.pocion, s.drenar

        def golpear(danio):
            """Aplica un golpe al rival: primero gasta su escudo (-3 de daño), luego resta PV sin bajar de 0."""
            nonlocal rival_pv, rival_esc
            if rival_esc:
                danio = max(0, danio - REDUCCION_ESCUDO)
                rival_esc = False
            danio = min(danio, rival_pv)  # los PV no bajan de 0
            rival_pv -= danio
            return danio

        if accion in ("Espada", "Rayo"):
            golpear(tirada)
        elif accion in ("Golpe sagrado", "Maldición"):
            if tirada >= 4:          # si falla "no pasa nada": el escudo del rival no se gasta
                golpear(6)
        elif accion == "Escudo":
            yo_esc = True
        elif accion == "Poción":
            yo_pv = min(yo_max, yo_pv + tirada + 2)   # nunca supera el valor inicial
            pocion = False
        elif accion == "Drenar vida":
            causado = golpear(tirada)
            yo_pv = min(yo_max, yo_pv + causado)
            drenar = False
        else:
            raise ValueError(f"Acción desconocida: {accion}")

        if persona:
            return Estado(s.turno + 1, yo_pv, rival_pv, yo_esc, rival_esc, pocion, drenar)
        return Estado(s.turno + 1, rival_pv, yo_pv, rival_esc, yo_esc, pocion, drenar)

    def resultados(self, s, accion):
        """Devuelve las consecuencias de una acción con probabilidades exactas.

        Recorre todas las caras del dado y junta las que dejan el mismo estado; Maldición queda
        en dos ramas de 1/2 (acierta con 4, 5 o 6). nodo de azar, ramas agrupadas, Fraction.
        """
        caras = self.dado(s, accion)
        if caras is None:
            return [(Fraction(1), self.aplicar(s, accion))]
        ramas = {}  # estado -> probabilidad (los dict conservan el orden de inserción)
        for tirada in range(1, caras + 1):
            nuevo = self.aplicar(s, accion, tirada)
            ramas[nuevo] = ramas.get(nuevo, Fraction(0)) + Fraction(1, caras)
        return [(p, nuevo) for nuevo, p in ramas.items()]

    def es_final(self, s):
        """Dice si la partida terminó: alguien llegó a 0 PV o se jugaron los 6 turnos.

        final, 0 PV, turnos.
        """
        return s.pv_paladin == 0 or s.pv_nigromante == 0 or s.turno == TURNOS

    def utilidad(self, s):
        """Dice quién ganó, desde el PNJ: +1 gana, -1 pierde, 0 empate.

        Gana quien deja al rival en 0 PV. Si nadie llega a 0, gana quien tiene más PV y, si
        están igual, empate. utilidad, empate, PV.
        """
        if s.pv_paladin == 0:
            return 1
        if s.pv_nigromante == 0:
            return -1
        if s.pv_nigromante > s.pv_paladin:
            return 1
        if s.pv_nigromante < s.pv_paladin:
            return -1
        return 0

    def mostrar(self, s):
        """Arma el texto de una línea con turno y PV para la consola.

        Entre corchetes muestra lo que sigue disponible: escudo activo, poción o Drenar vida
        sin usar. consola, texto, estado.
        """
        def extra(escudo, especial, nombre):
            """Arma la lista de marcas de un jugador, por ejemplo [escudo, poción]."""
            marcas = ["escudo"] if escudo else []
            if especial:
                marcas.append(nombre)
            return f" [{', '.join(marcas)}]" if marcas else ""
        return (f"Turno {s.turno + 1}/{TURNOS} | "
                f"Paladín {s.pv_paladin} PV{extra(s.escudo_paladin, s.pocion, 'poción')} | "
                f"Nigromante {s.pv_nigromante} PV{extra(s.escudo_nigromante, s.drenar, 'drenar')}")
