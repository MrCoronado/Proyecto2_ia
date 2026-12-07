
## 1. Algoritmo: minimax con decisiones aleatorias

El PNJ elige su acción recorriendo el árbol de juego completo, desde el estado actual hasta el final de la partida (máximo 6 turnos), sin cortar por profundidad y sin función de evaluación. Es minimax con un tercer tipo de nodo, el de azar.

| Nodo | Quién decide | Valor del nodo |
| --- | --- | --- |
| MAX | El PNJ | El mayor valor entre sus hijos |
| MIN | La persona (se asume que juega lo mejor posible) | El menor valor entre sus hijos |
| AZAR | El dado | La suma de P(r) · V(hijo) sobre cada resultado r del dado |
| Final | Nadie | Utilidad: +1 si gana el PNJ, −1 si gana la persona, 0 si empatan |

El valor siempre se mide desde el punto de vista del PNJ. Un valor positivo en el estado inicial significa que el PNJ tiene ventaja; uno negativo, que la tiene la persona.

$$
V(s) = \begin{cases} U(s) & \text{si } s \text{ es final} \\ \max_a \sum_r P(r)\,V(s') & \text{si juega el PNJ} \\ \min_a \sum_r P(r)\,V(s') & \text{si juega la persona} \end{cases}
$$

Aquí `a` es la acción, `r` el resultado del dado y `s'` el estado que queda después de `a` y `r`.

```
valor(s):
    si es_final(s): devolver utilidad(s)                 # +1, 0 o -1
    para cada acción a legal en s:
        v[a] = suma de p * valor(s') sobre (p, s') en resultados(s, a)   # nodo de azar
    si juega el PNJ:      devolver max(v)                # nodo MAX
    si juega la persona:  devolver min(v)                # nodo MIN

decidir(s): la acción con mejor v[a]; en empate, la primera de la tabla
```

### Decisiones de diseño

- **Probabilidades exactas.** Se usan fracciones (`Fraction` de Python), nunca decimales ni dados lanzados para estimar. Los dados solo se lanzan al simular una partida, con semilla configurable.
- **Ramas agrupadas.** Los resultados del dado que dejan el mismo estado forman una sola rama con la suma de sus probabilidades (por ejemplo, «sale 4, 5 o 6» es una rama de probabilidad 1/2).
- **Desempate.** Si dos acciones tienen el mismo valor, se elige la primera según el orden de las tablas del enunciado.
- **Memoria de estados.** El número de turno forma parte del estado, así que un mismo estado siempre tiene el mismo futuro y su valor se calcula una sola vez. El enunciado pide buscar hasta el final, sin cortar por profundidad y sin función de evaluación: la memoria no hace ninguna de las dos cosas ni cambia el resultado. El contador de nodos sigue contando el árbol completo, como si no hubiera memoria.
- **Separación del código.** El motor (`minimax.py`) no conoce ninguna regla de juego: solo usa las seis funciones del contrato `juego.py` (estado inicial, jugador, acciones, resultados, es final y utilidad).
- **Qué se muestra en cada turno del PNJ.** El valor de cada acción posible, la elegida, los nodos recorridos (árbol completo y estados distintos) y el tiempo.

## 2. Nodos de azar y sus probabilidades

Cada acción con dado genera un nodo de azar cuyas ramas y probabilidades salen de las tablas del enunciado, y son exactas. Las acciones sin dado generan un nodo de azar de una sola rama, con probabilidad 1. Si varias ramas dejan el mismo estado (por ejemplo, cuando un escudo reduce el daño a 0), se juntan en una sola sumando sus probabilidades.

### Opción 1: La cripta del nigromante

| Acción | Quien la usa | Dado | Ramas y probabilidad |
| --- | --- | --- | --- |
| Espada | Paladín | d4 | Daño 1, 2, 3 o 4: 1/4 cada una. Si el rival tiene escudo: daño 0 con 3/4 y daño 1 con 1/4 |
| Golpe sagrado | Paladín | d6, 4 o más | 6 de daño: 1/2. No pasa nada: 1/2. Si el rival tiene escudo: 3 de daño |
| Escudo | Ambos | Sin dado | Una rama: 1 |
| Poción (una vez) | Paladín | d4 + 2 | Recupera 3, 4, 5 o 6 PV: 1/4 cada una, sin pasar de 12 PV |
| Rayo | Nigromante | d4 | Igual que la Espada |
| Maldición | Nigromante | d6, 4 o más | Igual que el Golpe sagrado |
| Drenar vida (una vez) | Nigromante | d4 | Daño 1, 2, 3 o 4: 1/4 cada una; recupera tantos PV como daño causó, sin pasar de 11 PV |

### Opción 2: Emboscada en el puente

| Acción | Quien la usa | Dado | Ramas y probabilidad |
| --- | --- | --- | --- |
| Moverse | Ambos | Sin dado | Una rama: 1 |
| Correr | Exploradora | d6, 3 o más | Avanza 2: 4/6 = 2/3 (sale 3, 4, 5 o 6). Avanza 1: 2/6 = 1/3 (sale 1 o 2) |
| Atacar de cerca | Ambos | d4 | Daño 1, 2, 3 o 4: 1/4 cada una |
| Disparar | Ambos | d6, 4 o más | 2 de daño: 1/2. Falla: 1/2 |
| Esperar | Ambos | Sin dado | Una rama: 1 |

En Correr el éxito es con 3 o más (probabilidad 4/6), a diferencia de Disparar y de las acciones de la opción 1, que son con 4 o más (probabilidad 3/6).

## 3. Árbol de los dos últimos turnos de una partida real

El árbol cubre el turno 5 (juega la persona, nodo MIN) y el turno 6 (juega el PNJ, nodo MAX), calculado a mano sobre una partida real y comprobado con la herramienta `arbol_texto.py`.

1. Se juega una partida con el juego real y se anota el estado al empezar el turno 5.
2. Se dibuja el nodo MIN del turno 5 con un nodo de azar por cada acción legal. Debajo de cada rama del dado se dibuja el nodo MAX del turno 6, con sus nodos de azar y los estados finales.
3. Se calcula de abajo hacia arriba: la utilidad de cada final (+1, 0 o −1), en cada nodo de azar la suma de probabilidad por valor, en cada nodo MAX el mayor valor y en cada nodo MIN el menor.
4. Se compara cada valor con la salida de la herramienta.

**Pendiente:** insertar aquí el estado del turno 5 de la partida real, el árbol dibujado con sus probabilidades y valores, y la acción que elige cada jugador.

## 4. Opción 1: la cripta del nigromante (opciones, estado y ejecución)

### Opciones elegidas

El equipo escogió la **opción 1, la cripta del nigromante**, y la **opción 2, emboscada en el puente**.

En la cripta, el paladín (persona, 12 PV) y el nigromante (PNJ, 11 PV) se enfrentan durante 6 turnos alternados, empezando la persona. Gana quien deje al rival en 0 PV o, si se acaban los turnos, quien tenga más PV (con los mismos PV hay empate).

### Representación del estado

El estado es una tupla inmutable (`namedtuple` `Estado` en `cripta.py`) con 7 campos:

| Campo | Valores | Significado |
| --- | --- | --- |
| `turno` | 0 a 6 | Turnos ya jugados. Si es par juega la persona, si es impar el PNJ |
| `pv_paladin` | 0 a 12 | Puntos de vida del paladín |
| `pv_nigromante` | 0 a 11 | Puntos de vida del nigromante |
| `escudo_paladin` | True/False | El escudo del paladín está activo |
| `escudo_nigromante` | True/False | El escudo del nigromante está activo |
| `pocion` | True/False | El paladín aún tiene la poción |
| `drenar` | True/False | El nigromante aún tiene Drenar vida |

Estado inicial: `Estado(turno=0, pv_paladin=12, pv_nigromante=11, escudo_paladin=False, escudo_nigromante=False, pocion=True, drenar=True)`.

Se eligió una tupla inmutable porque dos estados iguales se comparan como iguales y se pueden usar como claves de diccionario. Así `resultados()` junta en una sola rama las caras del dado que dejan el mismo estado, y el motor puede recordar el valor de cada estado.

Las acciones se listan en el orden de la tabla del enunciado (Espada, Golpe sagrado, Escudo, Poción para el paladín; Rayo, Maldición, Escudo, Drenar vida para el nigromante), que es el orden de desempate. Escudo solo es legal si el escudo propio no está activo; Poción y Drenar vida, solo si no se han usado. Las ramas de azar de cada acción están en la sección 2.

### Decisiones de interpretación de las reglas

- El escudo se gasta con el siguiente golpe que reciba, aunque el daño quede en 0. Si la Maldición o el Golpe sagrado fallan, no hay golpe y el escudo sigue activo.
- Drenar vida cura lo que realmente causó, es decir, el daño después de restar el escudo.
- Los PV nunca bajan de 0 ni superan su valor inicial.

### Comprobación

`test_cripta.py` reproduce el ejemplo 3.1 del enunciado (turno 6, paladín 10, nigromante 7): Rayo −1/4, Maldición 0, Escudo −1, Drenar vida +1/2, y el PNJ escoge Drenar vida. También prueba el escudo, los topes de PV, las acciones de un solo uso y el final por 0 PV.

Valor del estado inicial calculado con el motor: **27/1024 ≈ +0.026** (ligera ventaja del nigromante). Valor de cada primera acción del paladín: Espada 89/1024, Golpe sagrado 27/1024, Escudo 59/512, Poción 67/128. Al paladín le conviene empezar con Golpe sagrado.

### Instrucciones para ejecutar

Requiere Python 3.8 o más reciente, sin librerías externas.

```bash
python consola.py               # partida contra el nigromante con semilla 0
python consola.py --semilla 7   # otra semilla; la misma semilla repite los mismos dados
python test_cripta.py           # pruebas de las reglas de la cripta
```

En cada turno se muestran el estado, la acción y el dado. En el turno del PNJ también se muestran el valor de cada acción, la elegida, los nodos recorridos y el tiempo.
