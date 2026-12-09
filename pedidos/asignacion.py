import random
from collections import deque


def asignar_discos(solicitudes, existencias):
    """Distribuye discos sin repetirlos dentro de cada caja."""
    # Cada caja puede recibir una unidad de cada disco elegible.
    origen, destino = ('origen',), ('destino',)
    red = {origen: {}, destino: {}}

    def conectar(a, b, capacidad):
        red.setdefault(a, {})[b] = capacidad
        red.setdefault(b, {})[a] = 0

    total = 0
    for clave, cantidad, discos_por_caja, opciones in solicitudes:
        opciones = list(dict.fromkeys(opciones))
        random.shuffle(opciones)
        for numero in range(1, cantidad + 1):
            caja = ('caja', clave, numero)
            conectar(origen, caja, discos_por_caja)
            total += discos_por_caja
            for producto in opciones:
                if existencias.get(producto, 0) > 0:
                    disco = ('disco', producto)
                    if disco not in red:
                        conectar(disco, destino, existencias[producto])
                    conectar(caja, disco, 1)

    # Reasignar discos cuando una elección impide completar otra caja.
    enviados = 0
    while enviados < total:
        padres = {origen: None}
        pendientes = deque([origen])
        while pendientes and destino not in padres:
            actual = pendientes.popleft()
            for vecino, capacidad in red[actual].items():
                if capacidad > 0 and vecino not in padres:
                    padres[vecino] = actual
                    pendientes.append(vecino)
        if destino not in padres:
            return None
        actual = destino
        while actual != origen:
            anterior = padres[actual]
            red[anterior][actual] -= 1
            red[actual][anterior] += 1
            actual = anterior
        enviados += 1

    resultado = {}
    for clave, cantidad, _, _ in solicitudes:
        resultado[clave] = []
        for numero in range(1, cantidad + 1):
            caja = ('caja', clave, numero)
            discos = [nodo[1] for nodo in red[caja]
                      if nodo[0] == 'disco' and red[nodo][caja] == 1]
            random.shuffle(discos)
            resultado[clave].append((numero, discos))
    return resultado
