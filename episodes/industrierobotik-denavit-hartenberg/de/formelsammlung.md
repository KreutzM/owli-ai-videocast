# Formelsammlung · klassische DH-Konvention
Spaltenvektoren und rechtshändige Frames. Intern stehen Winkel in Radiant und Wege in Metern. Für einen Winkel in Grad gilt φ_rad = φ_Grad · π/180. T_ab bildet Koordinaten von b nach a ab.

## Starrkörpertransformationen

- R = [x_b y_b z_b] in a; RᵀR=I, det R=+1.
- T_ab = [R t_ab; 0ᵀ 1], t_ab ist der Ursprung von b in a.
- Punkt p^(a)=R_ab p^(b)+t_ab (w=1); freie Richtung v^(a)=R_ab v^(b) (w=0).
- T_ac=T_ab T_bc. T_ba=T_ab⁻¹=[Rᵀ −Rᵀt_ab; 0ᵀ 1].

Bei einem passiven Koordinatenwechsel bleibt der geometrische Punkt fest. Bei einer aktiven Bewegung wird seine Lage im selben Bezugssystem geändert.

## Klassische Denavit-Hartenberg-Konvention

- Klassisches DH: z_(i−1) Gelenkachse i, x_i gemeinsame Normale, O_i ist Fußpunkt auf z_i; P_i ist Fußpunkt auf z_(i−1). y_i=z_i×x_i.
- θ_i: gerichteter Winkel von x_(i−1) zu x_i um +z_(i−1); d_i: Projektion P_i−O_(i−1) auf +z_(i−1); a_i: Projektion O_i−P_i auf +x_i; α_i: gerichteter Winkel von z_(i−1) zu z_i um +x_i. Rechte-Hand-Regel. Bei a≠0 kann x_i von P_i nach O_i gewählt werden (a≥0); andere konsistente Wahl möglich. Bei Schnitt x_i parallel zum Kreuzprodukt der gerichteten z-Achsen; bei Koaxialität freie senkrechte Richtung. Gleich-/gegenläufig parallele z: α=0/π. Nullstellungen und Offsets dokumentieren.
- A_i=Rz(θ_i) Tz(d_i) Tx(a_i) Rx(α_i). R-Gelenk: θ variabel; P-Gelenk: d variabel.
- c=cos θ, s=sin θ, C=cos α, S=sin α:

```text
A_i = [ c  -s C   s S   a c ]
      [ s   c C  -c S   a s ]
      [ 0     S     C     d ]
      [ 0     0     0     1 ]
```


## Modellvergleich und Werkzeug

- T_0,TCP=A_1…A_n T_n,TCP (gemeinsame Basis vorausgesetzt). Für das versionierte ABB-Modell: θ_i=q_i+Offset_i, T_6,TCP=Rz(π) Tz(0,12 m).
- 2R: x=L1 cos q1 + L2 cos(q1+q2), y=L1 sin q1 + L2 sin(q1+q2), Orientierung q1+q2.
- Kontrolle: geometrischer Abgleich oder zweite Modellbeschreibung; Modellübereinstimmung ist keine reale Messgenauigkeit.
