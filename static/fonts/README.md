# Fonts

Es werden ausschließlich lokal auf dem Betriebssystem installierte Schriftarten
verwendet (kein Google Fonts, kein CDN):

- Display (Überschriften): Georgia, "Times New Roman" (Serif)
- Body: "Segoe UI", Arial (Sans)

Beide Familien sind unter Windows lokal vorhanden. Das PDF wird mit
eingebetteten Teilfont-Mengen erzeugt; es findet **kein** Netzwerkzugriff
während des Renderns statt (durch Test abgesichert).

Für einen späteren Docker-Betrieb müssen vergleichbare Fonts im Image
installiert werden (z. B. `fonts-liberation` + `fonts-dejavu-core` im
Debian/Ubuntu-Kontext), da dort weder Segoe UI noch Georgia vorhanden sind.

## Premium-Layout: optionale OFL-Fonts (Drop-in)

Das Premium-Layout (`expose_v2`) nutzt standardmäßig "Palatino Linotype"
(Display) und "Segoe UI" (Body). Für Marken-Typografie können OFL-lizenzierte
WOFF2-Dateien in dieses Verzeichnis gelegt werden — sie werden beim Rendern
automatisch per `@font-face` eingebunden (weiterhin kein Netzwerkzugriff):

- `display-regular.woff2`, `display-medium.woff2`, `display-semibold.woff2`,
  `display-bold.woff2`, optional `display-italic.woff2`
  → Familie "ExposeDisplay" (z. B. Cormorant Garamond)
- `body-regular.woff2`, `body-medium.woff2`, `body-semibold.woff2`,
  `body-bold.woff2`, optional `body-italic.woff2`
  → Familie "ExposeBody" (z. B. Inter)

Variable Fonts vorher auf feste Schnitte instanzieren (z. B. mit
`fonttools varLib.instancer`) — feste Schnitte rendern über beide
Renderer-Pfade zuverlässiger. Lizenzdatei (OFL.txt) mit ablegen.
