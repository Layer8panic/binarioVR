# BITFALL: L'Archivio Binario

Documento di progetto (GDD). Descrive il gioco com'è stato costruito: quello che leggi qui si può provare su https://layer8panic.github.io/binarioVR/

**In una riga.** Avventura in VR in cui si impara il binario riparando a mano ventiquattro macchine, dai pesi delle potenze di 2 fino ai pacchetti di rete.

| | |
|---|---|
| Piattaforma | Meta Quest 3 e 3S dal browser del visore (WebXR). Stessa pagina su PC, LIM, telefono e tablet |
| Pubblico | Secondaria di secondo grado, biennio e triennio informatico. Va bene anche per chi parte da zero |
| Durata | 3-5 minuti a macchina, 20-35 minuti ad atto, circa 3 ore per tutto |
| Lingue | Italiano e inglese (testi, voce, sottotitoli) |
| Posizione | In piedi, seduti o liberi di muoversi nella stanza |
| Dati | Restano nel dispositivo. Nessun account, nessun server |

---

## 1. Progetto di gioco

### 1.1 Storia
Il **Bitfall** ha rotto la memoria del mondo in cinque parti. Chi gioca entra nel **Core di Silicio**, il centro dell'Archivio Binario, e viene accolto da **Nibble**, un robottino con quattro luci sul muso (quattro bit, appunto). Ogni porta del Core dà su una parte dell'Archivio. Ogni parte ha macchine ferme. Ogni macchina riparata restituisce la storia vera di un bug.

### 1.2 Mondi
| Mondo | Atto | Macchine | Com'è fatto |
|---|---|---|---|
| Il Core di Silicio | Hub | Banco di prova, bacheca dei bug, risultati | Cupola con occhio aperto sulle stelle, torre di wafer, sei porte da cui si vede davvero il mondo dall'altra parte |
| Le Dune delle Potenze | 1 | 4 | Tempio di arenaria tra le dune, piloni, acqua che torna |
| La Forgia del Complemento | 2 | 4 | Caverna di basalto con lava, maglio, maschere di bronzo |
| L'Officina Aritmetica | 3 | 4 | Capannone di mattoni, carroponte, viadotto con il treno dei riporti |
| Il Labirinto delle Porte | 4 | 4 | Marmo e ottone sotto la Via Lattea |
| La Città Encodata | 5 | 8 | Tetto di notte, insegne al neon, finestre che formano bit |
| La Sandbox del Bit | libera | 4 strumenti e il canestro binario | Terrazza sul mare all'alba |

### 1.3 Ciclo di gioco
1. **Guardi** la macchina: la stele a sinistra dice che cosa serve, lo schermo davanti mostra i numeri di adesso.
2. **Tocchi**: giri bit, tiri leve, sposti gettoni, trascini cursori. La macchina vera, dietro il banco, reagisce subito.
3. **Confermi**. Se è giusto la macchina lavora davanti a te. Se è sbagliato ricevi un messaggio che riconosce l'errore che hai fatto, non un "riprova" qualsiasi.
4. **Leggi** la spiegazione breve con i tuoi numeri dentro, prendi le stelle e passi al livello dopo.

Il ciclo dura da 40 secondi a 3 minuti. Quello lungo (una macchina intera) 3-5 minuti, un atto 20-35.

### 1.4 Livelli e progressione
Ogni macchina ha tre livelli:

| Livello | Scopo | Come si vede |
|---|---|---|
| 1. Esplora | capire la regola con numeri piccoli | spesso si completa da solo appena il risultato è giusto, tutti i controlli sono a vista |
| 2. Applica | usare la regola su un byte intero o al contrario | si conferma, i pesi restano visibili dove servono |
| 3. Sfida | caso limite, operazione inversa o metodo dei processori veri | meno aiuti a vista, spesso più giri di fila |

I mondi si visitano nell'ordine che si vuole: a scuola il docente deve poter partire dall'argomento del giorno. Il gioco consiglia però il percorso, con una freccia sulla prima macchina da fare e sulla prima porta non finita. I numeri cambiano a ogni partita, salvo quando il docente fissa un **numero di prova** (vedi 5.3).

Premi: da 1 a 3 stelle per livello; il blocco della macchina si accende sull'elica del Core; al terzo livello si sblocca una **scheda bug**, cioè un fatto storico vero (Ariane 5, Pentium, Pac-Man, Voyager 2...). Non ci sono punti a tempo, classifiche o premi casuali.

### 1.5 Riscontro
| Evento | Occhi | Orecchie | Mani |
|---|---|---|---|
| Passo sopra un comando | bordo che si accende | tocco leggerissimo | impulso di 8 ms |
| Giro un bit | la mattonella si ribalta, 1 pieno e chiaro, 0 vuoto e scuro | una nota: più il bit pesa, più è grave; più acuta per 1 che per 0 | 18 ms |
| Risposta giusta | riquadro verde con stelle e spiegazione, scintille, la macchina parte | accordo maggiore e campanelle | 120 ms |
| Risposta sbagliata | riquadro rosso con l'errore riconosciuto, Nibble scuote le luci | due note che scendono | 60 ms più forte |
| Macchina finita | la stele mostra la storia del bug | campana | come sopra |

### 1.6 Aiuti a gradini
Il tasto **?** ha tre gradini, uguali in tutte le macchine:

1. **Indizio**: la regola, senza numeri, e i comandi giusti lampeggiano.
2. **Metodo**: lo stesso ragionamento con i numeri di adesso.
3. **Te lo mostro**: a ogni pressione la macchina fa da sola una mossa giusta.

Chi usa il primo gradino può ancora prendere 2 stelle, chi arriva al terzo ne prende 1. Dopo due errori il tasto lampeggia. Dopo 75 secondi senza toccare niente Nibble ricorda che c'è. Si può spegnere nelle impostazioni.

---

## 2. Architettura didattica

### 2.1 Obiettivi e copertura
| Argomento | Dove | Chi finisce sa... |
|---|---|---|
| Bit, nibble, byte, word | Banco di prova, 1.1, 1.2 | dire quanti valori stanno in n bit |
| Sistema posizionale, MSB e LSB | 1.1 | scrivere e leggere numeri fino a 255 |
| Esadecimale e ottale | 1.2, 5.2 | convertire raggruppando i bit a 4 o a 3 |
| Frazioni e virgola fissa | 1.3 | scrivere un numero in Q4.4 e spiegare perché 0,1 non è esatto |
| Endianness | 1.4 | leggere una parola da memoria nei due ordini |
| Modulo e segno, CA1, CA2, eccesso | 2.1, 2.3 | cambiare segno e riconoscere la codifica |
| Overflow e underflow, flag C e V | 2.2, 3.2, Sandbox | distinguere riporto e overflow |
| IEEE 754 | 2.4, Sandbox | scomporre un float, riconoscere infinito, NaN e subnormali |
| Addizione, half e full adder, lookahead | 3.1 | sommare con i riporti e prevedere C4 |
| Sottrazione | 3.2 | farla con i prestiti e con NOT B + 1 |
| Moltiplicazione, Booth | 3.3 | usare shift e somme, anche con numeri negativi |
| Divisione, resto | 3.4 | seguire restoring e non-restoring |
| Porte logiche | 4.1 | ricavare la porta dalla tabella di verità |
| Maschere | 4.2 | accendere, spegnere, rovesciare ed estrarre bit |
| Shift e rotazioni | 4.3 | scegliere tra LSR e ASR |
| Trucchi sui bit | 4.4 | contare gli 1, riconoscere potenze di 2, scambiare con XOR |
| ASCII, UTF-8 | 5.1 | codificare una lettera accentata |
| Bitmap, RLE, RGB, alfa | 5.2 | leggere una riga di pixel in esadecimale |
| PCM | 5.3 | scegliere frequenza e calcolare il bitrate |
| Codice macchina | 5.8 | montare un programma byte per byte |
| CIDR | 5.4, Sandbox | trovare rete e prefisso |
| Parità, CRC, checksum | 5.5 | calcolare un controllo |
| Hamming | 5.6 | trovare e correggere un bit |
| XOR e chiave usa e getta | 5.7 | decifrare e capire perché la chiave non si riusa |
| Sensori e macchine a stati | 5.8 | leggere un byte impacchettato e applicare una transizione |

### 2.2 Esempi numerici, casi limite compresi
I valori sono stati calcolati con `src/core/bits.js`, lo stesso codice che corregge le prove.

**Conversioni.** 181 = 128+32+16+4+1 = `1011 0101` = 0xB5 = 0o265. 0xB6 = `10 110 110` = 0o266 = 182.

**Frazioni.** 5,75 in Q4.4 = `0101 1100`. 0,1 non è esatto: con 8 bit dopo la virgola il più vicino è 26/256 = 0,1015625, errore 0,0015625.

**Endian.** 0x12345678 in little endian si salva `78 56 34 12`.

**Complemento a 2.** +20 = `0001 0100`, NOT = `1110 1011`, +1 = `1110 1100` = −20. Caso limite: −128 = `1000 0000`, e il suo opposto è di nuovo −128.

| 8 bit | Somma senza segno | Con segno | C | V |
|---|---|---|---|---|
| 100 + 50 | 150 | 100 + 50 = −106 | 0 | 1 |
| 200 + 100 | 300 → 44 | −56 + 100 = 44 | 1 | 0 |
| 156 + 206 | 362 → 106 | −100 + (−50) = 106 | 1 | 1 |

**Quattro codifiche.** `1101 1000`: M+S −88, CA1 −39, CA2 −40, eccesso 127 +89.

**IEEE 754 a 16 bit** (segno 1, esponente 5 con eccesso 15, mantissa 10)

| Valore | Bit | Nota |
|---|---|---|
| 6,5 | `0 10001 1010000000` | 1,101 × 2² |
| −0,15625 | `1 01100 0100000000` | −1,01 × 2⁻³ |
| 65504 | `0 11110 1111111111` | il più grande normale |
| 2⁻¹⁴ | `0 00001 0000000000` | il più piccolo normale |
| 2⁻²⁴ | `0 00000 0000000001` | il più piccolo subnormale |
| +∞ | `0 11111 0000000000` | anche 65520 arrotonda qui |
| NaN | `0 11111 1000000000` | qualunque mantissa diversa da 0 |

Con 32 bit cambia solo la misura (1 + 8 + 23, eccesso 127): 0,1 = 0x3DCCCCCD = 0,100000001490116...

**Addizione.** 89 + 143 = 232, cinque riporti, C = 0. A 4 bit 11 + 6 = 17: resta `0001` e C4 = 1. Lookahead: G = `0010`, P = `1101`, C4 = G3 + P3G2 + P3P2G1 + P3P2P1G0 = 1.

**Sottrazione.** 9 − 6 = `0011` con due prestiti. 84 − 77: NOT 77 = `1011 0010`, somma + 1 = `0000 0111`, C = 1 (nessun prestito). 161 − 178 = `1110 1111`: 239 senza segno, −17 con segno, C = 0. È l'underflow.

**Moltiplicazione.** 13 × 9 = 13 + 104 = 117. Booth, −4 × 6 a 4 bit: coppie `00` niente, `10` −M, `11` niente, `01` +M, totale −24.

**Divisione.** 13 : 3, restoring: 1<3 → 0; 3≥3 → 1, R 0; 0<3 → 0; 1<3 → 0. Q = `0100`, R = 1. Non-restoring, 22 : 5: resti −4, −3, 0, −4, −3, poi correzione +5. Q = 4, R = 2.

**Maschere.** `1011 0001` OR `0010 0010` = `1011 0011`. `1011 0111` AND `1111 0000` = `1011 0000`. `1011 0001` XOR `0000 1110` = `1011 1111`. (0xB6 & 0x38) >> 3 = 6.

**Spostamenti.** −24 ASR 2 = −6, −24 LSR 2 = 58. `1001 0110`: LSL `0010 1100`, ROL `0010 1101`, ROR `0100 1011`.

**Testo.** è = U+00E8 = `C3 A8` in UTF-8. € = `E2 82 AC`.

**Suono.** 15 kHz campionato a 22,05 kHz si sente a 7,05 kHz. CD: 44100 × 16 × 2 = 1411 kbit/s.

**Reti.** 192.168.10.77/26: rete .64, broadcast .127, 62 host. Per 50 computer basta /26, per 63 serve /25.

**Controlli.** CRC-3 di `1101` con polinomio `1011` = `001`, si spedisce `1101001`. Checksum di 200, 100, 50: 350 → 95, rovesciato 160.

**Hamming (7,4).** Dati `1011` → `0110011`. Se si riceve `0110111` i controlli dicono posto 5.

**XOR.** "S" (0x53) con chiave 0x5A dà 0x09, e 0x09 con 0x5A ridà "S".

### 2.3 Errori tipici riconosciuti
Il gioco non dice solo "sbagliato". Confronta la risposta con quelle che darebbe chi ragiona in un certo modo. Alcuni esempi:

| Macchina | Se rispondi così... | ...il messaggio dice |
|---|---|---|
| 1.1 | bit allo specchio | il bit più pesante è a sinistra |
| 1.4 | cifre rovesciate dentro il byte | si rovesciano i byte, non le cifre |
| 2.1 | solo NOT | è il complemento a 1, manca +1 |
| 2.2 | somma giusta e flag sbagliato | guarda i segni degli addendi |
| 2.4 | esponente senza eccesso | aggiungi 15 |
| 3.2 | A + NOT B senza +1 | risultato più basso di un'unità |
| 4.2 | maschera al contrario | con AND i bit da tenere vanno a 1 |
| 4.3 | LSR su un negativo | diventerebbe positivo |
| 5.1 | carattere accentato in un byte | è Latin-1 |
| 5.4 | dimentica rete e broadcast | due indirizzi non si usano |
| 5.7 | OR al posto di XOR | 1 e 1 danno 0 |

In tutto i messaggi mirati sono 178. Ogni errore finisce anche nel registro, con il suo nome.

---

## 3. Interfaccia, mani, vibrazione, suono

### 3.1 Interfaccia dentro il mondo
Nel visore non ci sono menu che volano davanti agli occhi. Tutto sta sugli oggetti.

| Oggetto | Misure | A che cosa serve |
|---|---|---|
| Banco | piano di 166 × 56 cm a 94 cm da terra, inclinato di 18° | comandi, a portata di mano (55-75 cm) |
| Schermo di lettura | 148 × 26 cm, a 1 m | i numeri di adesso |
| Stele | 110 × 128 cm, a 1,9 m, girata di 40° verso chi gioca | missione, schema, aiuti, spiegazione |
| Macchina | da 2 a 6 m | l'effetto di quello che fai |
| Bacheca dei bug e risultati | nel Core, a 4,9 m dal centro | storie e consegna al docente. Toccandole da lontano ci si avvicina |
| Pannello Opzioni | nel Core, accanto al banco di prova | voce, musica, modo di spostarsi e di girarsi, senza uscire dal visore |
| Nibble | 21 cm, a 1,7 m, un po' a destra | voce guida e sottotitoli sotto di lui |

Regole seguite: testo minimo 2 cm a 1,9 m (circa 0,6°), righe corte, carattere Atkinson Hyperlegible, fatto per chi vede poco. Il colore non basta mai da solo: l'1 è pieno e l'0 è vuoto, il giusto ha ✓ e lo sbagliato ha ✗.

Su schermo si aggiungono una barra in basso (macchina prima, dopo, aiuto, conferma), una scheda con la missione per i telefoni e i pannelli Mappa, Risultati e Impostazioni.

### 3.2 Comandi
| Azione | Mani nude | Controller | Mouse e tocco |
|---|---|---|---|
| Premere, girare un bit | spingi con l'indice, oppure punta e pizzica | spingi con la punta, oppure punta e grilletto | clic |
| Leve, cursori, tamburi, volanti | pizzica e trascina | afferra e trascina | trascina, rotellina |
| Gettoni | pizzica, porta sulla sede, apri | afferra, porta, lascia | clic: va da solo nella sede libera |
| Lanciare le sfere | pizzica e lancia | afferra e lancia | clic sull'anello |
| Spostarsi | punta il pavimento, pizzica e lascia | levetta avanti e lascia, oppure camminata libera | clic sul pavimento, WASD |
| Girarsi | con il corpo | levetta di lato, a scatti di 30° o fluida | trascina il vuoto |
| Tornare al Core | tocca la porta alle spalle | uguale | uguale, o Mappa |

Ogni comando accetta sia il tocco diretto sia il raggio. L'impulso del dito viene riconosciuto quando la punta attraversa la superficie, così il tasto si muove davvero sotto il dito.

### 3.3 Comodità
Teletrasporto come modo base, camminata libera facoltativa con vignetta. Buio di 90 ms durante il salto. Gioco da seduti: se la testa è sotto 1,36 m il mondo si alza finché il banco torna all'altezza giusta. Opzione "meno movimento": niente ondeggiamenti e scintille ridotte. Nessun movimento di camera forzato nel visore.

### 3.4 Suono
Effetti con posizione nello spazio (HRTF). Le note dei bit seguono una scala pentatonica: accendere un byte intero suona come una melodia, e a orecchio si sente se il bit è pesante o leggero. Ogni mondo ha un ambiente e una musica in ciclo. Quando Nibble parla la musica si abbassa. Tutti i suoni sono calcolati da `tools/suoni.py`; la voce è sintetica (Kokoro).

---

## 4. Architettura tecnica

### 4.1 Perché WebXR e non Unity
Gli appunti di partenza pensavano a Unity e OpenXR. Qui serviva un gioco **online a un link**, da aprire subito in classe senza installare niente e senza passare dallo store. Quindi: three.js e WebXR, che sul Quest 3 usano lo stesso strato OpenXR del sistema. Il prezzo è rinunciare ad Application SpaceWarp e agli shader di Unity; per questo quasi tutta la luce è calcolata prima.

### 4.2 Dalla modellazione allo schermo
1. **Texture e cieli**: foto CC0 di Poly Haven e ambientCG, preparate da `tools/textures.py` e `tools/cieli.py`, compresse in KTX2 (sul Quest diventano ASTC).
2. **Modelli**: ogni mondo è uno script Python per Blender (`tools/mondi/w*.py`). Si rifà tutto da zero con un comando.
3. **Luce**: Cycles calcola i rimbalzi e li salva in una mappa di luce fino a 3072 × 3072, più una sonda per i riflessi. Il rumore lo toglie Open Image Denoise.
4. **Pacchetto**: `tools/pack.mjs` comprime la geometria con meshoptimizer.
5. **Gioco**: `src/`, unito da esbuild in un solo file, senza CDN.

### 4.3 Moduli
| File | Compito |
|---|---|
| `core/bits.js` | tutta la matematica, senza grafica. 1,1 milioni di controlli automatici |
| `core/gfx.js`, `post.js` | caricamento mondi, materiali, curva colore, bagliore, foto 8K |
| `core/batch.js` | pezzi mobili in quattro disegni soli, lettere 3D nitide a ogni distanza |
| `core/input.js` | mouse, tocco, controller e mani con le stesse regole |
| `core/kit.js` | bit, tasti, leve, tamburi, gettoni, cursori, volanti |
| `core/postazione.js` | livelli, aiuti, errori, stelle, schermi |
| `core/app.js`, `mondo.js` | ciclo, visore, spostamenti, cambio di mondo |
| `worlds/*.js` | le macchine |

Ogni livello è un oggetto con le stesse voci: testo, controllo della risposta, errori riconosciuti, aiuti, e la funzione che fa la prossima mossa giusta. Quella funzione serve due volte: all'aiuto "te lo mostro" e alle prove automatiche, che giocano da sole tutta l'avventura.

### 4.4 Prestazioni
| Voce | Limite che mi sono dato | Com'è |
|---|---|---|
| Fotogrammi | 90 al secondo su Quest 3 | da misurare sul visore, vedi 5.6. Se non li tiene, il gioco aumenta la foveazione e poi passa a 72 fissi |
| Disegni per fotogramma | meno di 60 | 23-31 |
| Triangoli | meno di 300 mila | 75-200 mila |
| Luci in tempo reale | 1 | 1, solo sui pezzi mobili e solo di giorno |
| Texture | compresse | KTX2 → ASTC |
| Primo avvio | meno di 30 MB | circa 17 MB. Ogni altro mondo si scarica quando ci entri, da 16 a 34 MB |

Foveazione attiva, risoluzione del visore 1,2×, `BatchedMesh` per i pezzi mobili, nessuna ombra dinamica. Su PC il gioco scende di qualità da solo se il computer non ce la fa.

### 4.5 Che cosa vuol dire "8K" qui
- I panorami dei sei mondi sono larghi **8192 pixel**. Quello dell'Hub è a 4096, perché si vede solo attraverso la cupola.
- Su PC il tasto **Foto 8K** salva un'immagine vera di **7680 × 4320**.
- Il Quest 3 ha 2064 × 2208 pixel per occhio: nel visore l'immagine non può essere 8K, con nessun gioco. Il panorama 8K serve proprio a riempire quei pixel, perché di un giro completo se ne vede solo un pezzo alla volta.

---

## 5. Valutazione, dati, accessibilità, qualità

### 5.1 Stelle
| Stelle | Quando |
|---|---|
| ★★★ | nessun aiuto e al massimo un errore |
| ★★ | un aiuto, oppure due o tre errori |
| ★ | due aiuti o più, oppure più di tre errori, oppure con "te lo mostro" |

Padronanza di un atto = stelle prese / stelle possibili. Rifare un livello non toglie mai stelle già prese.

### 5.2 Dati raccolti
Per ogni livello finito: macchina, livello, stelle, errori, aiuti, se è stato mostrato, secondi, data. A parte, quante volte è uscito ogni errore riconosciuto. Restano in `localStorage`, si scaricano in CSV per Excel e si azzerano con un tasto.

### 5.3 Consegna al docente
Il risultato intero sta in un codice di 36 caratteri: 24 macchine × 3 livelli × 2 bit di stelle, più minuti, aiuti ed errori, più un CRC a 8 bit. È scritto in binario davvero, e chi ha finito la Dogana sa anche come funziona il controllo.
Il QR apre il **registro del docente** (`docente.html`): tabella della classe, dettaglio per macchina, le tre macchine più difficili, CSV, stampa. Dal registro si preparano anche link con **numero di prova**, così tutta la classe trova gli stessi numeri.

### 5.4 Accessibilità
Sottotitoli sempre disponibili e voce che si può spegnere. Testo della stele in tre misure. Forma e simbolo oltre al colore. Gioco con una mano sola: nessuna macchina ne chiede due. Mancini. Gioco da seduti. Meno movimento ed effetti. Nessun limite di tempo. Da tastiera: frecce, Invio per confermare, H per l'aiuto, M per la missione. Lingua cambiabile in qualunque momento.

### 5.5 Italiano e inglese
Ogni testo è una coppia `['italiano', 'english']` scritta accanto al codice che la usa: non può esistere una riga in una lingua sola, e la prova automatica lo controlla. Virgola o punto decimale seguono la lingua.

### 5.6 Controllo qualità
**Prove automatiche**

- [x] `npm test`: matematica, confronto esaustivo su 8 bit
- [x] partita completa di tutte le macchine e di tutti i livelli, con il comando "prossima mossa"
- [x] 40 numeri di prova diversi per ogni livello: nessuno parte già risolto, nessun testo mancante, due lingue
- [x] codice dei risultati: andata, ritorno e rifiuto di un codice con una lettera sbagliata
- [x] caricamento di ogni mondo senza errori in console
- [x] visore emulato (IWER, l'emulatore WebXR di Meta, profilo Quest 3): ingresso in VR, tocco con la punta, raggio, teletrasporto con la levetta, mani nude che prendono un gettone e lo mettono nella sede
- [x] schermo del visore separato dalla pagina, come sul Quest: tutti e due gli occhi vedono la scena, anche dopo un cambio di mondo
- [x] senza internet: scaricato tutto dal pulsante, spento il server, riaperti un mondo, una macchina, il registro
- [x] rete che cade mentre si cambia mondo: su schermo c'è *Riprova*, nel visore riparte da solo appena torna
- [x] PC con la grafica 3D spenta: al posto di una pagina nera c'è scritto che cosa fare
- [x] testi e schemi dentro la stele in italiano e in inglese, con le tre misure di carattere e tutti i messaggi

Si rifanno con `npm test`, `npm run test:partita`, `npm run test:semi`, `npm run test:visore`.

**Da fare sul visore** (non si può provare senza averlo in mano)

- [ ] 90 fotogrammi al secondo in ogni mondo, soprattutto Città e Forgia (Meta Quest Developer Hub o OVR Metrics Tool)
- [ ] altezza del banco in piedi e da seduti
- [ ] mani nude: tasti piccoli della mantissa (macchina 2.4) e tamburi
- [ ] lancio delle sfere nel canestro
- [ ] volume della voce rispetto a musica e ambiente
- [ ] venti minuti di gioco senza fastidi

**Pubblicazione**

1. `npm install && npm run build` (scrive `app/` e `offline.json`)
2. `npm test`
3. commit su `main`: GitHub Pages pubblica da solo
4. aprire il sito in una finestra anonima, controllare Hub, una macchina per atto, registro
5. dal visore: aprire il link, "Scarica per giocare senza internet"

---

## 6. Tutte le macchine

Tempi: il primo è di chi va spedito, il secondo di chi legge tutto e sbaglia un paio di volte. Per finire un livello la condizione è sempre la stessa, risposta esatta, quindi nella tabella c'è che cosa deve essere esatto.

| N. | Macchina | Meccanica | Livello 1 | Livello 2 | Livello 3 | Giusto quando | Min |
|---|---|---|---|---|---|---|---|
| 1.1 | La Chiusa | accendi i piloni, tamburi | numero a 4 bit | byte → decimale | decimale → byte | la somma dei pesi è il numero | 2-4 |
| 1.2 | Il Forno Esadecimale | piastrelle nel forno, tamburi | nibble → cifra | byte → 2 cifre | esadecimale → ottale | stesse cifre | 2-5 |
| 1.3 | La Clessidra delle Frazioni | pesi dopo la virgola | 4 bit frazionari | Q4.4 | 0,1 e simili | valore esatto, o errore minimo al livello 3 | 3-5 |
| 1.4 | La Biblioteca della Memoria | gettoni sugli scaffali | big endian, 2 byte | little endian, 4 byte | lettura da memoria | ordine dei byte | 2-4 |
| 2.1 | L'Incudine del Segno | colpi di maglio NOT e +1 | cambia segno | leggi un negativo | numero uguale al suo opposto | valore in CA2 | 2-5 |
| 2.2 | La Campana dell'Overflow | ruota dei numeri, leve | somma a 4 bit, 2 giri | somma a 8 bit, 2 giri | flag C e V, 3 giri | bit e flag | 4-7 |
| 2.3 | Le Quattro Maschere | valori sotto le maschere | 4 bit | 8 bit | scrivi nella codifica chiesta, 2 giri | quattro valori, o il byte | 3-6 |
| 2.4 | Il Prisma IEEE 754 | tre raggi, 16 bit | positivo | negativo | ∞, NaN, subnormale | 16 bit esatti | 4-8 |
| 3.1 | Il Treno dei Riporti | colonne e carrello | 4 bit con riporti | 8 bit e c8 | G, P e C4 | somma e riporti | 3-6 |
| 3.2 | Il Binario dei Prestiti | colonne | prestiti | A + NOT B + 1 | risultato negativo | differenza, valore | 3-6 |
| 3.3 | La Pressa Shift-and-Add | pressa, cursore | somma o salta | scegli gli spostamenti | Booth | sequenza di passi | 3-6 |
| 3.4 | Lo Scivolo della Divisione | casse sullo scivolo | restoring | quoziente e resto | non-restoring | Q, R con R < D | 3-6 |
| 4.1 | I Cancelli Logici | porta nella sede | 1 porta | 2 porte in fila | uscita a 8 bit | tabella uguale in tutte le righe | 2-5 |
| 4.2 | Il Muro delle Maschere | operazione e maschera | set | clear e toggle | estrai un campo | giusto per tutti i 256 valori di x | 3-6 |
| 4.3 | La Turbina dei Bit | scatti a destra e sinistra | × e : per potenze di 2 | mosse minime | ASR contro LSR, 2 giri | registro uguale all'obiettivo | 3-6 |
| 4.4 | L'Altare dei Trucchi | cristalli | conta gli 1 | potenze di 2 | scambio con XOR | numero, scelta, scambio | 2-4 |
| 5.1 | Il Telegrafo dei Caratteri | byte da trasmettere | ASCII | bit 5 e cifre, 2 giri | UTF-8 a 2 byte | byte esatti | 3-6 |
| 5.2 | Il Cartellone dei Pixel | LED, tamburi, cursori RGB | riga ↔ esadecimale, 2 giri | RLE | colore e trasparenza, 2 giri | pixel, corse, colore | 4-7 |
| 5.3 | Il Sintetizzatore PCM | 8 cursori sull'onda | quantizza | frequenza minima | bitrate e peso, 2 giri | livelli, Nyquist, conto | 4-7 |
| 5.4 | Il Router CIDR | AND con la maschera | indirizzo di rete | stessa rete? 3 giri | prefisso per H host | rete, scelta, prefisso | 3-6 |
| 5.5 | La Dogana dei Pacchetti | nastro e varco | parità, 4 pacchetti | CRC passo per passo | checksum, 2 giri | scelta, passi, byte | 4-7 |
| 5.6 | La Torre di Hamming | tre cerchi che si intrecciano | errore con cerchi accesi | cerchi spenti | prepara la parola | parola corretta | 3-5 |
| 5.7 | La Cassaforte XOR | caveau | decifra | trova la chiave | chiave usata due volte | byte esatto | 2-5 |
| 5.8 | La Centrale IoT | leva, tamburi, robot | leggi il sensore | prossimo stato, 4 giri | programma in codice macchina | campi, stato, pacco al suo posto | 4-8 |

**Strumenti liberi della Sandbox**

| N. | Strumento | Che cosa fa |
|---|---|---|
| 6.1 | La Calcolatrice dei Bit | un registro da 16 bit letto in undici modi insieme (segno, CA1, eccesso, Q8.8, FP16, ASCII, RGB565...) |
| 6.2 | L'ALU Trasparente | sedici operazioni a 8 o 16 bit con flag Z, N, C, V e accumulatore |
| 6.3 | L'Oscilloscopio Logico | due segnali disegnati con i bit, sei porte, uscita nel tempo |
| 6.4 | Il Generatore di Sottoreti | maschera, rete, primo e ultimo host, broadcast, numero di host |
| | Il Canestro Binario | otto anelli con i pesi del byte: si lanciano sfere finché la somma è il numero chiesto |

Il tasto **Esporta** salva lo stato in JSON su schermo e lo mostra come QR sulla stele: inquadrandolo, lo strumento si riapre uguale su un altro dispositivo.

---

## 7. Fonti delle storie sui bug
Schaerbeek 2003, Venona, borsa di Vancouver, F00F, Gandhi: Wikipedia in inglese (Electronic voting in Belgium, Venona project, Vancouver Stock Exchange, Pentium F00F bug, Nuclear Gandhi). NUXI: lista TUHS. Exchange Y2K22: Microsoft Tech Community. Excel 2007: Joel on Software. Pac-Man: The Cutting Room Floor. Far Lands: Minecraft Wiki. Voyager 2: NASA JPL. Boeing 787: Federal Register, direttiva FAA 2015-09-07. Le altre (Ariane 5, Pentium FDIV, falena di Harvard, Quake III, 44100 Hz dei CD, IANA 2011, Hamming ai Bell Labs, Gangnam Style, CAFEBABE) sono fatti noti di storia dell'informatica.
