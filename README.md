# 3D-Druck Gewinde - Fusion 360 Add-In

Ein leistungsstarkes Fusion 360 Add-In zur Erzeugung von parametrischen, 100% 3D-druckoptimierten Gewinden. Im Gegensatz zur Standard-Gewindefunktion von Fusion 360 generiert dieses Add-In Gewindeprofile, die speziell für den FDM- und SLA-Druck ausgelegt sind – ohne Überhänge, ohne Support-Bedarf und mit perfekten Ein- und Ausläufen.

## Features

- **NEU in V2: Absolute Nenndurchmesser-Logik:** Die Geometrie des Gewindes ist im Raum fixiert (z.B. exakt 60,0 mm für S60x6), vollkommen unabhängig von der Größe des CAD-Zylinders, auf den es projiziert wird. Dadurch kann das Loch/der Bolzen im CAD beliebig gezeichnet werden, ohne dass das Gewinde seine Norm-Maße verliert.
- **NEU in V2: Live-Vorschau (Real-time Preview):** Begutachte die Auswirkungen von Parameteränderungen in Echtzeit (rot visualisiert), bevor das Gewinde in die Timeline geschrieben wird.
- **Automatische Innen-/Außengewinde-Erkennung:** Wähle einfach eine Zylinderfläche aus. Das Add-In erkennt automatisch, ob es sich um einen Bolzen oder ein Loch handelt, und passt die Fräsrichtung entsprechend an.
- **Druckoptimierte Profile:** 
  - *Rundgewinde (Kugelprofil):* Sanfte, weiche Rillen. Ideal zum Schrauben ohne Verkanten. Verwendet native Kreisbögen für stufenlose Geometrie und vermeidet scharfe Kanten.
  - *Trapezgewinde:* Klassisches, robustes Gewinde für mechanische Belastung. Einstellbare Flankenwinkel (z.B. für 45° Überhänge ohne Support druckbar!).
  - *Sägegewinde:* Asymmetrisches Profil für hohe axiale Kräfte in eine Richtung.
- **Flanken tauschen (Umkehren):** Ein Klick genügt, um asymmetrische Profile (wie Sägegewinde) spiegelverkehrt zu erzeugen – perfekt, wenn man den Deckel (Mutter) passend zum Tank konstruieren muss.
- **Sanfter Ein- und Auslauf (Radial Fade-Out):** Die Gewinderille endet nicht abrupt mit einer harten Kante, sondern taucht weich und tangential in die Wand ein (Kosinus-Kurven-Fade). Das verhindert scharfe Bruchkanten und erleichtert das Ansetzen der Schraube massiv.
- **Dynamische Kollisionserkennung:** Das Add-In berechnet automatisch, ob es sich um ein Durchgangsloch oder ein Sackloch handelt. Bei Sacklöchern wird der Gewindeauslauf intelligent auf den verbleibenden Raum gestaucht, sodass das Gewinde maximal tief nutzbar ist, ohne in den Boden zu krachen.
- **Presets & Eigene Werte:** Vorinstallierte Presets für IBC-Deckel und Wasserkanister (mit normgerechten 60, 100, 165 mm Außendurchmessern, exakten Tiefen und 10°/45° Winkeln), aber auch 100% manuelle Eingabe aller Parameter möglich.
- **FDM-Clearance (Toleranz):** Eingebauter Offset für den 3D-Druck, der bei Muttern das Gewinde nach außen drückt und bei Schrauben nach innen, damit beide Teile sofort out-of-the-box ineinander passen.

## Installation (Fusion 360)

1. Lade diesen Ordner (`CustomThreadAddIn`) herunter oder klone das Repository.
2. Öffne **Fusion 360**.
3. Gehe im Menü auf **Dienstprogramme (Utilities)** > **Skripte und Zusatzmodule (Scripts and Add-Ins)** (oder drücke `Shift + S`).
4. Wechsle auf den Tab **Zusatzmodule (Add-Ins)**.
5. Klicke auf das grüne **+** Symbol neben "Meine Zusatzmodule" ("My Add-Ins").
6. Navigiere zu dem heruntergeladenen Ordner `CustomThreadAddIn` und wähle ihn aus.
7. Das Add-In erscheint nun in der Liste. Klicke unten auf **Ausführen (Run)**.
8. (Optional) Setze einen Haken bei "Beim Start ausführen (Run on Startup)", um das Add-In dauerhaft zu aktivieren.

## Verwendung

Nach der Installation findest du das Tool im Arbeitsbereich "Konstruktion" unter dem Reiter **Volumenkörper > Erstellen (Solid > Create) > 3D-Druck Gewinde**.

1. Klicke auf das Tool.
2. Wähle die Zylinderfläche (Innen oder Außen) aus, auf die das Gewinde geschnitten werden soll.
3. Wähle ein Preset oder stelle deine eigenen Werte (Steigung, Profiltyp) ein.
4. Wähle die gewünschte Gewindelänge (standardmäßig wird die volle Zylinderlänge genutzt).
5. Klicke auf "OK" – das Gewinde wird als Feature in der Timeline erstellt!

## Technische Details & Problemlösungen

Dieses Add-In verwendet Fusions API (`features.sweepFeatures`) anstelle von standardmäßigen Spulen (Coils), um den dynamischen weichen Auslauf zu realisieren. Um den in Fusion berüchtigten `ASM_SWEEP_ILLEGAL_SURFACE` Fehler zu vermeiden, wurde die Leitkurve so programmiert, dass sie G1- und G2-stetig in die Wand übergeht (Kosinus-Verlauf).

Außerdem wurde das Kugel-Profil auf 95% der Steigung berechnet (die restlichen 5% bleiben als winzige flache Spitze stehen), um Zero-Thickness Geometry Fehler (`ASM_INCONS_FACE`) zu vermeiden, an denen native Fusion Sweeps häufig scheitern. Für den 3D-Druck schmilzt diese mikroskopische Fläche ohnehin zu einer runden Kante.
