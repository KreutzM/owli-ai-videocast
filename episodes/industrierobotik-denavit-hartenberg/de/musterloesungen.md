# Musterlösungen · Entwurf

1. Rz(90°) (2,1,0)ᵀ=(-1,2,0)ᵀ. Addition von (1,0,0) ergibt den Punkt (0,2,0). Die Richtung bleibt (-1,2,0). Rückweg: Rᵀ[(0,2,0)ᵀ-(1,0,0)ᵀ]=(2,1,0)ᵀ.
2. Rz Tx: Ursprung (0,1,0); Tx Rz: (1,0,0). Die Orientierungen sind gleich, aber die Positionsspalten unterscheiden sich.
3. Beispielsweise z_0 durch (0,0,0), z_1 durch (0,7 m,0,0) in kartesischer Schreibweise (x=0,7 m); beide entlang +z. x_1 entlang +x, a_1=0,7 m, α_1=0. Die gemeinsame Normale darf axial verschoben werden; d hängt von der Wahl der Ursprünge ab. Für schneidende und koaxiale Achsen a=0, mit unterschiedlichem Spielraum bei der Wahl der Normalenrichtung.
4. Zeile 1: θ=30°, d=0, a=1, α=0. Zeile 2: θ=60°, d=0, a=0,7, α=0. Mit c1=√3/2, s1=1/2, c2=1/2, s2=√3/2:

```text
A1 = [ c1 -s1 0 c1  ]    A2 = [ c2 -s2 0 0,7 c2 ]
     [ s1  c1 0 s1  ]         [ s2  c2 0 0,7 s2 ]
     [  0   0 1  0  ]         [  0   0 1      0 ]
     [  0   0 0  1  ]         [  0   0 0      1 ]

T02 = [ 0 -1 0 √3/2 ]
      [ 1  0 0  1,2 ]
      [ 0  0 1    0 ]
      [ 0  0 0    1 ]
```

Trigonometrische Kontrolle: x=cos30°+0,7 cos90°=√3/2, y=sin30°+0,7 sin90°=1,2; Orientierung 90°.
5. Die beiden Positionen sind (1,060;0;1,455) m und (0;1,060;1,455) m. Orientierungen und vollständige Matrizen reproduzierbar mit `python-beispiel.py`; bei q1=90° wird die gesamte Nullpose links mit Rz(π/2) multipliziert. DH und URDF sind zwei Rechenbeschreibungen desselben idealisierten Modells, keine Messung.
