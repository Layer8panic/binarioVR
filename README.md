# BITFALL: L'Archivio Binario

Avventura in realtà virtuale per imparare i numeri binari con le mani.

**Gioca: https://layer8panic.github.io/binarioVR/**

Funziona su Meta Quest 3 e 3S (dal browser del visore), PC, LIM, telefono e tablet. Italiano e inglese. Niente da installare, nessun account, i risultati restano nel dispositivo.

![Il Core di Silicio](media/copertina.jpg)

## Che cosa c'è dentro
- **Sette mondi** con luce calcolata, texture fotografiche e panorami fino a 8K
- **24 macchine**, tre livelli ciascuna: potenze di 2, esadecimale, frazioni, endian, complemento a 2, overflow, IEEE 754, somme, prestiti, Booth, divisione, porte logiche, maschere, shift, ASCII e UTF-8, bitmap, RLE, RGB, PCM, CIDR, CRC, Hamming, XOR, macchine a stati, linguaggio macchina
- **Sandbox** con calcolatrice a 16 bit, ALU, oscilloscopio logico, generatore di sottoreti e un canestro binario
- Aiuti a tre gradini, errori tipici riconosciuti, 24 storie vere di bug
- **[Registro del docente](https://layer8panic.github.io/binarioVR/docente.html)**: raccoglie i risultati con un QR e prepara prove con numeri uguali per tutti

![Dune, Forgia, Officina, Labirinto, Città e Sandbox](media/mondi.jpg)

## Documenti
- [Guida per il docente](docs/GUIDA_DOCENTE.md)
- [Documento di progetto completo](docs/GDD.md)
- [Materiali e licenze](assets/CREDITS.md)

## Link utili
| Link | Porta a |
|---|---|
| `?s=2.4` | macchina 2.4 |
| `?s=2.4&l=3` | macchina 2.4, livello 3 |
| `?s=2.4&l=3&seme=7` | la stessa prova, con gli stessi numeri per chiunque apra il link |
| `?w=citta` | un mondo: `core`, `dune`, `forgia`, `officina`, `labirinto`, `citta`, `sandbox` |
| `?lang=en` | inglese |

## Per chi vuole modificarlo
```
npm install
npm run build     # scrive app/app.js, app/docente.js e offline.json
npm test          # controlla la matematica
npm run test:partita   # gioca da solo tutte le macchine (serve Chrome)
npm run test:visore    # la stessa cosa in un Quest 3 emulato
npm start         # http://localhost:8000
```
Il codice sta in `src/`. Le macchine sono in `src/worlds/`, una per blocco: testi, controllo della risposta, errori riconosciuti e aiuti sono tutti lì.

I mondi si rifanno con Blender come modulo Python (`pip install bpy`). Le foto, gli oggetti e i cieli di partenza vanno scaricati nella cartella `lavoro/` (l'elenco è in [CREDITS](assets/CREDITS.md)), oppure in un'altra indicata con la variabile `LAVORO`:

```
python3 tools/mondi/w1_dune.py          # modella il mondo e calcola la luce
node tools/pack.mjs lavoro/out dune     # lo comprime in assets/w/
```

Il calcolo della luce richiede da 10 a 40 minuti per mondo su un PC normale.

Codice con licenza MIT.
