"""Aprueba la política bloqueada y las skills actuales. Lo corre una persona después de revisarlas.   python sellar.py"""
from agente.politica import sellar

for nombre, h in sellar().items():
    print(f"aprobado  {h[:16]}…  {nombre}")
