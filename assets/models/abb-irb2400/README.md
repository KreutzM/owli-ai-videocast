# ABB IRB 2400

Das Modell umfasst eine URDF mit relativen Pfaden, sieben COLLADA-Sichtnetze (`.dae`) und die sieben von der URDF referenzierten STL-Kollisionsnetze. Das Render-Skript lädt die URDF und die Sichtnetze. [Render-Anleitung](../../../episodes/kreutzer-dissertation/de/export.md)

Die URDF stammt aus der von URDFBase vorbereiteten Fassung des ROS-Industrial-Modells. Die Anpassung der Mesh-Pfade auf `meshes/` ist im mitgelieferten [NOTICE](NOTICE.txt) dokumentiert. Die DAE- und STL-Netze sind bytegleich mit dem Stand `d14aa23e51ed6e57066b027c2422c6ea14c6c745` aus `abb_irb2400_support/meshes/irb2400/`. Das Quellpaket steht unter Apache 2.0. [Quellpaket](https://github.com/ros-industrial/abb/tree/d14aa23e51ed6e57066b027c2422c6ea14c6c745/abb_irb2400_support) · [Lizenztext](LICENSE)
