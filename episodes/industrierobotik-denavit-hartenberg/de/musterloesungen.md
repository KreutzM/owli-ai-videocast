# Musterlösungen · Denavit-Hartenberg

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

## Vollständige ABB-Sollmatrizen (gerundet)

```text
q=0:              q1=90°:
[ 0  0  1 1,060 ] [ 0 -1  0     0 ]
[ 0  1  0     0 ] [ 0  0  1 1,060 ]
[-1  0  0 1,455 ] [-1  0  0 1,455 ]
[ 0  0  0     1 ] [ 0  0  0     1 ]
```

Die Rotationen sind Ry(π/2) bzw. Rz(π/2) Ry(π/2).

## 6 · Gerichtete DH-Zeile

Beide x-Achsen zeigen in dieselbe Richtung, also ist θ=0°. Vom alten Ursprung zum ersten Fußpunkt geht es 0,38 m in positiver z-Richtung. Entlang der Normalen liegen 0,65 m in positiver x-Richtung. Gleichgerichtete z-Achsen ergeben α=0°. Bei entgegengesetztem zweitem z und gleicher x-Wahl beträgt α=180°. θ, d und a behalten ihre Werte.

## 7 · Windschiefe Gelenkachsen

Schreibe P(s)=(0;0;s) und Q(r)=(0,4;0,3+r;−0,2) in Metern. Q−P muss senkrecht zu +z und +y sein. Damit sind −0,2−s=0 und 0,3+r=0. Die Fußpunkte sind P=(0;0;−0,2) m und O_i=Q=(0,4;0;−0,2) m. Ihre Verbindung zeigt in +x und hat Länge 0,4 m. Also x_i=(1;0;0) und y_i=z_i×x_i=(0;0;−1).

Von x_(i−1)=+y nach x_i=+x dreht man um +z um −90°. Von z_(i−1)=+z nach z_i=+y dreht man um +x um −90°. Der erste Fußpunkt liegt in negativer z-Richtung. Die Zeile ist daher θ=−90°, d=−0,2 m, a=+0,4 m, α=−90°.

Im vorherigen DH-Frame mit Achsen (+y, −x, +z) lautet die Matrix:

```text
A_i = [  0  0  1    0 ]
      [ −1  0  0 −0,4 ]
      [  0 −1  0 −0,2 ]
      [  0  0  0    1 ]
```

Die Translationsspalte (0;−0,4;−0,2) entspricht im Referenzsystem (0,4;0;−0,2) m. Die drei Rotationsspalten beschreiben im Referenzsystem +x, −z und +y. Dies sind die geometrisch konstruierten Achsen des neuen Frames.
