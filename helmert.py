"""Motor matemático Helmert 2D, adaptado del programa académico V1.08 de Rodrigo Orellana Ramírez."""
import math
import numpy as np

def calcular_helmert(puntos):
    if len(puntos) < 2:
        raise ValueError("Se requieren al menos dos puntos comunes.")
    A, L = [], []
    for nombre, n1, e1, n2, e2 in puntos:
        A.extend(([1., 0., n1, -e1], [0., 1., e1, n1]))
        L.extend((n2, e2))
    A = np.asarray(A, dtype=float)
    L = np.asarray(L, dtype=float)
    if not np.isfinite(A).all() or not np.isfinite(L).all():
        raise ValueError("Las coordenadas deben ser números finitos.")
    if np.linalg.matrix_rank(A) < 4:
        raise ValueError("La geometría de los controles no permite estimar cuatro parámetros.")
    X = np.linalg.lstsq(A, L, rcond=None)[0]
    residuos = A @ X - L
    no, eo, a, b = map(float, X)
    k = math.hypot(a, b)
    gl = 2 * len(puntos) - 4
    vtv = float(residuos @ residuos)
    return dict(No=no, Eo=eo, a=a, b=b, k=k,
                angulo=math.degrees(math.atan2(b, a)), ppm=(k-1)*1e6,
                gl=gl, vtv=vtv, sigma0=math.sqrt(vtv/gl) if gl else None,
                residuos=residuos)

def transformar(norte, este, parametros):
    return (parametros['No'] + parametros['a']*norte - parametros['b']*este,
            parametros['Eo'] + parametros['b']*norte + parametros['a']*este)
