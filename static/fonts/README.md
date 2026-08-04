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
