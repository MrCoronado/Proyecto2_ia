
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