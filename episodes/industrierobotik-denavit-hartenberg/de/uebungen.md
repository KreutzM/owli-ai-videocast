# Übungen · Entwurf

1. T_01=Tx(1 m) Rz(90°). Bestimme die Koordinaten des lokalen Punktes (2,1,0) und der freien Richtung (2,1,0) in Frame 0. Transformiere den Punkt zurück.
2. Vergleiche den Ursprung nach Rz(90°) Tx(1 m) und Tx(1 m) Rz(90°). Warum reicht der Vergleich der Rotationsblöcke nicht aus?
3. Konstruiere klassische DH-Frames für zwei parallele z-Achsen im Abstand 0,7 m. Nenne die Freiheit bei der Ursprungswahl. Wie ändert sich a bei schneidenden bzw. koaxialen Achsen?
4. Ebener 2R-Roboter L1=1 m, L2=0,7 m, q1=30°, q2=60°. Stelle Tabelle, A1, A2 und T_02 auf. Prüfe mit trigonometrischer Projektion.
5. Versionierter ABB IRB 2400: Alle q=0, danach nur q1=90°. Berechne die vollständige TCP-Matrix mit dem festen Tool-Faktor. Vergleiche mit URDF. Warum ist dies keine Aussage über reale Robotergenauigkeit?

Hinweis: Winkel in der Rechnung intern in Radiant. Klassische und modifizierte DH-Konvention nicht mischen.

6. Gleichgerichtete z-Achsen im Abstand 0,65 m, P=(0;0;0,38) m, O_i=(0,65;0;0,38) m, O_(i−1)=0, beide x nach +x. Bestimme die gerichteten DH-Parameter. Wiederhole mit entgegengesetzter z-Richtung bei gleicher x-Wahl.
