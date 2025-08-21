# -*- coding: utf-8 -*-
"""
Triqui (Tic-Tac-Toe) 3x3 con Minimax + poda Alfa-Beta.
Autor: (tu nombre)
Descripción:
 - Representa el tablero 3x3
 - Función heurística: ganador/perdedor/empate
 - Genera sucesores colocando fichas en casillas vacías
 - Minimax con poda alfa-beta para elegir la mejor jugada
 - Permite juego Humano vs IA por consola
"""

from typing import List, Tuple, Optional
import math
import random

# --------- Representación del estado ---------
# Tablero como lista de 9 celdas: índices 0..8
#  0 | 1 | 2
# ---+---+---
#  3 | 4 | 5
# ---+---+---
#  6 | 7 | 8
#
# 'X' y 'O' son fichas; ' ' (espacio) celda vacía.

WIN_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # filas
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # columnas
    (0, 4, 8), (2, 4, 6)              # diagonales
]

def crear_tablero() -> List[str]:
    return [' '] * 9

def imprimir_tablero(b: List[str]) -> None:
    def celda(i):
        # Muestra el número 1..9 si está vacía para facilitar al usuario
        return str(i + 1) if b[i] == ' ' else b[i]
    print()
    print(f" {celda(0)} | {celda(1)} | {celda(2)} ")
    print("---+---+---")
    print(f" {celda(3)} | {celda(4)} | {celda(5)} ")
    print("---+---+---")
    print(f" {celda(6)} | {celda(7)} | {celda(8)} ")
    print()

def celdas_vacias(b: List[str]) -> List[int]:
    return [i for i, v in enumerate(b) if v == ' ']

def hay_ganador(b: List[str], jugador: str) -> bool:
    return any(all(b[i] == jugador for i in linea) for linea in WIN_LINES)

def estado_terminal(b: List[str]) -> bool:
    return hay_ganador(b, 'X') or hay_ganador(b, 'O') or not celdas_vacias(b)

# --------- Heurística ---------
def evaluar(b: List[str], ia: str, humano: str, profundidad: int) -> int:
    """
    Heurística de terminales:
      +10 - profundidad si gana la IA (prefiere ganar rápido)
      -10 + profundidad si gana el humano (prefiere perder tarde)
      0 en empate o no-terminal (cuando se usa profundidad tope)
    """
    if hay_ganador(b, ia):
        return 10 - profundidad
    if hay_ganador(b, humano):
        return -10 + profundidad
    return 0  # empate o estado no terminal en búsquedas con tope

# --------- Generación de sucesores ---------
def aplicar_jugada(b: List[str], idx: int, jugador: str) -> List[str]:
    nb = b.copy()
    nb[idx] = jugador
    return nb

# --------- Minimax con poda Alfa-Beta ---------
def minimax(b: List[str],
            maximizando: bool,
            ia: str,
            humano: str,
            alpha: int = -math.inf,
            beta: int = math.inf,
            profundidad: int = 0,
            tope: Optional[int] = None) -> Tuple[int, Optional[int]]:
    """
    Devuelve (valor, mejor_movimiento)
    - maximizando: True si le toca a la IA, False si le toca al humano
    - tope: limitar profundidad (None explora completo; en triqui es rápido)
    """
    # Condiciones de parada
    if estado_terminal(b) or (tope is not None and profundidad >= tope):
        return evaluar(b, ia, humano, profundidad), None

    if maximizando:
        mejor_valor = -math.inf
        mejor_mov = None
        for idx in celdas_vacias(b):
            hijo = aplicar_jugada(b, idx, ia)
            valor, _ = minimax(hijo, False, ia, humano, alpha, beta, profundidad + 1, tope)
            if valor > mejor_valor:
                mejor_valor, mejor_mov = valor, idx
            alpha = max(alpha, valor)
            if beta <= alpha:  # poda
                break
        return mejor_valor, mejor_mov
    else:
        peor_valor = math.inf
        peor_mov = None
        for idx in celdas_vacias(b):
            hijo = aplicar_jugada(b, idx, humano)
            valor, _ = minimax(hijo, True, ia, humano, alpha, beta, profundidad + 1, tope)
            if valor < peor_valor:
                peor_valor, peor_mov = valor, idx
            beta = min(beta, valor)
            if beta <= alpha:  # poda
                break
        return peor_valor, peor_mov

def mejor_jugada(b: List[str], ia: str, humano: str, tope: Optional[int] = None) -> int:
    # Para agregar algo de variedad, elegimos aleatoriamente entre jugadas con mismo valor
    mejor_valor = -math.inf
    candidatos = []
    for idx in celdas_vacias(b):
        hijo = aplicar_jugada(b, idx, ia)
        valor, _ = minimax(hijo, False, ia, humano, -math.inf, math.inf, 1, tope)
        if valor > mejor_valor:
            mejor_valor = valor
            candidatos = [idx]
        elif valor == mejor_valor:
            candidatos.append(idx)
    return random.choice(candidatos)

# --------- Interacción con el usuario ---------
def pedir_movimiento(b: List[str]) -> int:
    while True:
        try:
            val = input("Elige una casilla (1-9): ").strip()
            idx = int(val) - 1
            if idx not in range(9):
                print("Debe ser un número entre 1 y 9.")
                continue
            if b[idx] != ' ':
                print("Esa casilla ya está ocupada.")
                continue
            return idx
        except ValueError:
            print("Entrada inválida. Intenta de nuevo.")

def jugar():
    print("\n=== Triqui con IA (Minimax + Alfa-Beta) ===")
    # Elección de fichas y turno
    humano = ''
    while humano not in ['X', 'O']:
        humano = input("¿Quieres ser X o O? (X empieza): ").strip().upper()
    ia = 'O' if humano == 'X' else 'X'
    turno_ia = (humano == 'O')  # si humano elige O, la IA empieza

    # Puedes limitar la profundidad si lo deseas (por defecto None = búsqueda completa)
    tope_profundidad = None  # o un entero como 6 si quieres “niveles de dificultad”

    tablero = crear_tablero()
    imprimir_tablero(tablero)

    while True:
        if turno_ia:
            print("Turno de la IA...")
            mov = mejor_jugada(tablero, ia, humano, tope_profundidad)
            tablero[mov] = ia
        else:
            print("Tu turno.")
            mov = pedir_movimiento(tablero)
            tablero[mov] = humano

        imprimir_tablero(tablero)

        # Verificamos terminal
        if hay_ganador(tablero, ia):
            print("La IA ha ganado. ¡Buen intento!")
            break
        if hay_ganador(tablero, humano):
            print("¡Has ganado! 🎉")
            break
        if not celdas_vacias(tablero):
            print("Es un empate.")
            break

        turno_ia = not turno_ia

if __name__ == "__main__":
    jugar()
