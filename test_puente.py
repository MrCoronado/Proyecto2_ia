"""Comprobaciones de las reglas del puente. Ejecutar: python test_puente.py

Cada assert revisa un caso: estado inicial, acciones legales, dados de Correr y Disparar,
bloqueos del movimiento, daño y finales, y que las probabilidades sumen 1.
pruebas, assert, reglas, acciones legales.
"""

from fractions import Fraction as F

from puente import Puente, Estado

juego = Puente()

# Estado inicial: E en (2,1), G en (2,4), 7 y 4 PV, le toca a la persona.
s0 = juego.estado_inicial()
assert s0 == Estado(0, (2, 1), (2, 4), 7, 4)
assert juego.jugador(s0) == "PERSONA"

# Al inicio la exploradora no puede ir a la izquierda (columna 0), puede correr
# (columnas 2 y 3 libres) y puede disparar (distancia 3), pero no atacar de cerca.
assert juego.acciones(s0) == ["Moverse arriba", "Moverse abajo", "Moverse derecha",
                              "Correr", "Disparar", "Esperar"]

# Correr: d6 3 o más avanza 2 (4/6), si no avanza 1 (2/6). Dos ramas exactas.
assert juego.resultados(s0, "Correr") == [(F(1, 3), Estado(1, (2, 2), (2, 4), 7, 4)),
                                          (F(2, 3), Estado(1, (2, 3), (2, 4), 7, 4))]

# Disparar: d6 4 o más hace 2 de daño. Dos ramas de 1/2.
assert [p for p, _ in juego.resultados(s0, "Disparar")] == [F(1, 2), F(1, 2)]
assert juego.aplicar(s0, "Disparar", 4).pv_goblin == 2
assert juego.aplicar(s0, "Disparar", 3).pv_goblin == 4

# Correr bloqueado: el goblin está en una de las 2 casillas de la derecha.
s = Estado(0, (2, 2), (2, 4), 7, 4)
assert "Correr" not in juego.acciones(s)
# Correr desde la columna 4: la columna 6 no existe.
s = Estado(2, (1, 4), (3, 1), 7, 4)
assert "Correr" not in juego.acciones(s)
assert "Moverse derecha" in juego.acciones(s)

# Correr desde la columna 3 con las columnas 4 y 5 libres: si sale 3+, cruza y gana.
s = Estado(2, (1, 3), (2, 4), 7, 4)
cruza = juego.aplicar(s, "Correr", 5)
assert cruza.exploradora == (1, 5) and juego.es_final(cruza) and juego.utilidad(cruza) == -1
assert juego.aplicar(s, "Correr", 2).exploradora == (1, 4)

# El goblin no puede entrar en la columna 5 ni salir del puente.
s = Estado(1, (2, 2), (1, 4), 7, 4)
assert juego.jugador(s) == "PNJ"
assert juego.acciones(s) == ["Moverse abajo", "Moverse izquierda", "Disparar", "Esperar"]

# Nadie entra a la casilla del rival; adyacentes: se puede atacar de cerca.
s = Estado(1, (2, 3), (2, 4), 7, 4)
assert "Moverse izquierda" not in juego.acciones(s)
assert "Atacar de cerca" in juego.acciones(s) and "Disparar" not in juego.acciones(s)
assert [p for p, _ in juego.resultados(s, "Atacar de cerca")] == [F(1, 4)] * 4

# Atacar de cerca: daño d4 y los PV no bajan de 0. La exploradora gana si el goblin cae.
s = Estado(0, (2, 3), (2, 4), 7, 3)
fin = juego.aplicar(s, "Atacar de cerca", 4)
assert fin.pv_goblin == 0 and juego.es_final(fin) and juego.utilidad(fin) == -1

# Si la exploradora llega a 0 PV, gana el goblin.
s = Estado(1, (2, 3), (2, 4), 2, 4)
fin = juego.aplicar(s, "Atacar de cerca", 3)
assert fin.pv_exploradora == 0 and juego.es_final(fin) and juego.utilidad(fin) == 1

# Pasan los 6 turnos sin cruzar: gana el goblin (no hay empates).
fin = Estado(6, (2, 3), (2, 4), 7, 4)
assert juego.es_final(fin) and juego.utilidad(fin) == 1

# Las probabilidades de cada acción suman 1.
assert all(sum(p for p, _ in juego.resultados(s0, a)) == 1 for a in juego.acciones(s0))

print("Todas las pruebas del puente pasaron.")
