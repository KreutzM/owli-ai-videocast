# Formelsammlung · klassische DH-Konvention (Entwurf)
Spaltenvektoren, rechtshändige Frames, Meter/Radiant. T_ab bildet Koordinaten von b nach a ab.

- R = [x_b y_b z_b] in a; RᵀR=I, det R=+1.
- T_ab = [R p; 0ᵀ 1], p ist der Ursprung von b in a.
- Punkt [x,y,z,1]ᵀ → [Rp+p₀,1]ᵀ; freie Richtung [x,y,z,0]ᵀ → [Rv,0]ᵀ.
- T_ac=T_ab T_bc; T_ba=T_ab⁻¹=[Rᵀ −Rᵀp; 0ᵀ 1].
- Klassisches DH: z_(i−1) Gelenkachse i, x_i gemeinsame Normale, O_i auf z_i; y_i=z_i×x_i.
- A_i=Rz(θ_i) Tz(d_i) Tx(a_i) Rx(α_i). R-Gelenk: θ variabel; P-Gelenk: d variabel.
- c=cos θ, s=sin θ, C=cos α, S=sin α:

```text
A_i = [ c  -s C   s S   a c ]
      [ s   c C  -c S   a s ]
      [ 0     S     C     d ]
      [ 0     0     0     1 ]
```

- T_0,TCP=A_1…A_n T_n,TCP (gemeinsame Basis vorausgesetzt). Für das versionierte ABB-Modell: θ_i=q_i+Offset_i, T_6,TCP=Rz(π) Tz(0,12 m).
- 2R: x=L1 cos q1 + L2 cos(q1+q2), y=L1 sin q1 + L2 sin(q1+q2), Orientierung q1+q2.
- Kontrolle: geometrischer Abgleich oder zweite Modellbeschreibung; Modellübereinstimmung ist keine reale Messgenauigkeit.
