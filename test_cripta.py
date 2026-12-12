"""Comprobaciones de las reglas de la cripta. Ejecutar: python test_cripta.py

Cada assert revisa un caso: el ejemplo 3.1 del enunciado con minimax, el escudo, los topes de PV,
las acciones de un solo uso, el final por 0 PV y que las probabilidades sumen 1.
pruebas, assert, reglas, ejemplo del enunciado.
"""

from fractions import Fraction as F

from cripta import Cripta, Estado
from minimax import evaluar_acciones

juego = Cripta()

# Ejemplo 3.1 del enunciado: turno 6, paladín 10, nigromante 7, sin escudos, con Drenar.
s = Estado(5, 10, 7, False, False, False, True)
d = evaluar_acciones(juego, s)
accion, valores = d.accion, d.valores
assert valores == {"Rayo": F(-1, 4), "Maldición": 0, "Escudo": -1, "Drenar vida": F(1, 2)}, valores
assert accion == "Drenar vida"

# Maldición junta las caras iguales: solo dos ramas de 1/2.
assert [p for p, _ in juego.resultados(s, "Maldición")] == [F(1, 2), F(1, 2)]

# Escudo: reduce 3 el siguiente daño (mínimo 0) y se gasta.
s = Estado(1, 12, 11, True, False, True, True)
assert juego.aplicar(s, "Rayo", 2) == Estado(2, 12, 11, False, False, True, True)
assert juego.aplicar(s, "Maldición", 6).pv_paladin == 9
assert juego.aplicar(s, "Maldición", 1).escudo_paladin  # si falla, el escudo sigue
assert "Escudo" not in juego.acciones(Estado(0, 12, 11, True, False, True, True))

# Drenar cura lo que causa (después del escudo) sin pasar de 11; la poción no pasa de 12.
assert juego.aplicar(Estado(1, 12, 5, True, False, True, True), "Drenar vida", 4)[1:3] == (11, 6)
assert juego.aplicar(Estado(1, 12, 10, False, False, True, True), "Drenar vida", 4)[1:3] == (8, 11)
assert juego.aplicar(Estado(0, 9, 11, False, False, True, True), "Poción", 4).pv_paladin == 12
assert "Poción" not in juego.acciones(Estado(2, 9, 11, False, False, False, True))

# Final por 0 PV antes de los 6 turnos.
fin = juego.aplicar(Estado(0, 12, 3, False, False, True, True), "Espada", 4)
assert juego.es_final(fin) and juego.utilidad(fin) == -1

# Probabilidades de cada acción suman 1 en el estado inicial.
s0 = juego.estado_inicial()
assert all(sum(p for p, _ in juego.resultados(s0, a)) == 1 for a in juego.acciones(s0))

print("Todas las pruebas de la cripta pasaron.")
