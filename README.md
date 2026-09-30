# Ursuppe

Ein lebender Wassertropfen unter dem Mikroskop. Aus einfachen Einzellern entwickeln sich
von selbst Mehrzeller, Jäger und kleine Tierchen. Niemand schreibt vor, was entsteht: Jede Art
ist das Ergebnis von Vererbung, Mutation und Fressen-oder-gefressen-Werden.

## Starten

`index.html` im Browser öffnen, per Doppelklick oder über einen beliebigen Webserver.
Es wird nichts installiert. Nötig ist ein Browser mit WebGL2 (Chrome, Edge, Firefox oder Safari).

Die Welt wird im Browser gespeichert. Beim nächsten Öffnen holt sie die verpasste Zeit
im Schnelldurchlauf nach, höchstens 30 Minuten.

## Wie das Leben funktioniert

Jedes Lebewesen besteht aus Zellen auf einem Sechseckgitter. Sein Bauplan steht im Genom.

| Zelle     | Aufgabe                                |
|-----------|----------------------------------------|
| Grünzelle | gewinnt Energie aus Licht              |
| Mundzelle | frisst Nährstoffe und fremde Zellen    |
| Geißel    | treibt das Wesen an                    |
| Auge      | sieht Futter und Feinde                |
| Panzer    | hält Bisse ab                          |
| Stachel   | verletzt Angreifer                     |

- Jede Zelle kostet Energie. Wer genug gesammelt hat, teilt sich.
- Bei der Teilung mutiert das Kind: Zellen kommen dazu, fallen weg oder wechseln ihre Aufgabe.
- Ein kleines Nervennetz (9 Eingänge, 6 Neuronen, 2 Ausgänge) verbindet Augen und Geißeln.
  Es wird mitvererbt und mutiert ebenfalls.
- Weicht der Bauplan weit genug von seiner Art ab, entsteht eine neue Art mit eigenem Namen.
- Grünzellen beschatten sich gegenseitig, deshalb bleibt Licht knapp.

## Bedienung

| Werkzeug      | Taste | Wirkung                                                      |
|---------------|-------|--------------------------------------------------------------|
| Beobachten    | 1     | ziehen verschiebt, Mausrad oder zwei Finger zoomen, Klick wählt aus |
| Futter        | 2     | gedrückt halten streut Nährstoffe                            |
| Lampe         | 3     | die Lichtquelle folgt dem Zeiger                             |
| Strömung      | 4     | ziehen erzeugt eine Strömung                                 |
| Bestrahlen    | 5     | Kinder der Getroffenen mutieren eine Zeit lang viermal so stark |
| Aussetzen     | 6     | setzt einen Einzeller oder einen Klon des gewählten Tiers aus |

Leertaste pausiert, `F` folgt dem gewählten Tier, `Esc` schließt Panels.
Unter „Umwelt“ lassen sich Licht, Wärme, Mutationsrate und Nährstoffzufluss einstellen.

## Aufbau

| Datei           | Inhalt                                                    |
|-----------------|-----------------------------------------------------------|
| `js/sim.js`     | Simulation: Genom, Körper, Gehirn, Ökologie, Arten, Speichern |
| `js/render.js`  | WebGL2-Darstellung: Membranen, Organellen, Kaustik, Bloom |
| `js/ui.js`      | Info-Panel, Zeitleiste, Chronik, Meldungen                |
| `js/main.js`    | Start, Hauptschleife, Eingabe, Speichern                  |

`sim.js` läuft auch ohne Browser in Node.js. So lässt sich die Evolution im Schnelldurchlauf testen:

```js
require('./js/sim.js');
const w = new globalThis.U.World();
for (let i = 0; i < 30 * 60 * 10; i++) w.step(); // 10 Minuten Simulationszeit
console.log(w.stats());
```

Das Simplex-Rauschen im Shader stammt von Ashima Arts und Stefan Gustavson (MIT-Lizenz).
