# Guida per il docente

BITFALL si apre da un link, senza installare niente: https://layer8panic.github.io/binarioVR/

Funziona su Meta Quest 3 e 3S (dal browser del visore), su PC, sulla LIM, su telefono e tablet. Va bene anche con un visore solo per tutta la classe.

## Prima della lezione
1. Prova il link **dalla rete della scuola**. Se la rete è lenta apri il gioco una volta e premi **Impostazioni → Scarica per giocare senza internet** (circa 155 MB): da lì in poi parte anche scollegato. Va fatto su ogni dispositivo.
2. Sul Quest apri il **browser**, scrivi il link, poi **Entra in VR**. La prima volta il visore chiede il permesso: accettalo.
3. Se vuoi che tutti abbiano gli stessi numeri, prepara il link dal registro (più sotto).

## In dieci minuti
- **LIM o PC:** apri il gioco, *Gioca su schermo*. Nel Core passa per una porta e clicca il pavimento davanti a una macchina.
- **La stele a sinistra** dice che cosa fare. **I comandi** sono sul banco. **Conferma** controlla la risposta.
- **?** dà un aiuto in tre gradini: indizio, metodo con i numeri di adesso, "te lo mostro".
- **⟲** ricomincia il livello con numeri nuovi.
- Al terzo livello esce la storia vera di un bug: è un buon gancio per parlarne in classe.

## Che cosa scegliere
| Se stai facendo... | Macchine | Tempo |
|---|---|---|
| Binario e decimale | 1.1 | 5 min |
| Esadecimale e ottale | 1.2, poi 5.2 livello 1 | 10 min |
| Frazioni, virgola fissa | 1.3 | 5 min |
| Memoria, byte, indirizzi | 1.4 | 5 min |
| Numeri negativi | 2.1, 2.3 | 10 min |
| Overflow | 2.2, 3.2 livello 3 | 10 min |
| Virgola mobile | 1.3, 2.4 | 12 min |
| Aritmetica dell'ALU | 3.1, 3.2, 3.3, 3.4 | 25 min |
| Porte logiche | 4.1 | 5 min |
| Operatori bit a bit in C, Java, Arduino | 4.2, 4.3, 4.4 | 15 min |
| Codifica di testi, immagini, suoni | 5.1, 5.2, 5.3 | 18 min |
| Reti, sottoreti | 5.4, Sandbox 6.4 | 12 min |
| Controllo degli errori | 5.5, 5.6 | 12 min |
| Crittografia | 5.7 | 5 min |
| Architettura, linguaggio macchina | 5.8, Sandbox 6.2 | 12 min |

## Tre modi per usarlo
**Un visore solo.** Uno gioca, gli altri vedono la stessa scena alla LIM con *Trasmetti* del Quest. Prima di ogni conferma la classe scrive su carta la propria risposta. Cambio ogni macchina.

**Aula di informatica.** Tutti su PC con lo stesso link di prova. Chi finisce passa al livello dopo o alla Sandbox.

**A casa.** Metti il link in Classroom. Va bene anche il telefono, girato in orizzontale.

## Prove uguali per tutti
Apri https://layer8panic.github.io/binarioVR/docente.html e vai su **Prepara una prova**: scegli macchina, livello e un numero di prova. Il link che esce porta dritto lì, con gli stessi numeri per ognuno. Cambia il numero di prova e cambiano i dati. Con 0 ognuno ha numeri diversi.

## Risultati
Lo studente scrive il suo nome all'inizio. Alla fine:

- su schermo apre **Risultati** e ti mostra il QR, oppure ti manda il codice di 36 caratteri;
- nel visore il QR è sulla parete destra del Core, dietro chi entra.

Tu lo inquadri con la fotocamera del telefono: si apre il **registro** e la riga si aggiunge da sola. Usa sempre lo stesso telefono, perché i dati restano lì. Dal registro scarichi il CSV per Excel oppure stampi.

Come leggere le stelle: 3 vuol dire da solo, 2 con un aiuto o qualche errore, 1 con molto aiuto. Guarda la colonna Aiuti: tanti aiuti e pochi errori di solito significano che lo studente non ha provato prima di chiedere.

Il codice non è una firma. Ha un controllo contro gli errori di copiatura, ma chi vuole può rifare la prova più volte. Per un voto conviene averli davanti.

## Domande da fare in classe
- **1.1** Quanti obelischi servono per arrivare a 1000? *(10)*
- **1.3** Perché in tanti linguaggi 0,1 + 0,2 non fa 0,3?
- **1.4** Se leggo con l'endian sbagliato mi accorgo dell'errore?
- **2.1** Perché con 8 bit c'è −128 ma non +128?
- **2.2** Può esserci riporto senza overflow? E il contrario?
- **3.1** Che cosa cambia per il processore se la somma è a 64 bit?
- **4.2** Come accendi il bit 5 di un registro senza toccare gli altri? *(`x |= 1 << 5`)*
- **4.3** In Java `>>` e `>>>` fanno la stessa cosa?
- **5.4** Perché in una /30 ci stanno solo due computer?
- **5.5** La parità si accorge di due bit sbagliati? *(no)*
- **5.7** Che cosa succede se uso due volte la stessa chiave?

## Sicurezza con il visore
- Spazio libero di almeno 2 × 2 metri e *confine* del Quest attivo. Da seduti basta la sedia: c'è l'opzione *Gioco da seduto*.
- Turni di 10-15 minuti. Al primo fastidio si toglie il visore.
- Il produttore indica l'uso dai 10 anni in su, con account gestito dai genitori fino ai 12. Verifica le regole della tua scuola.
- Pulisci la mascherina tra uno studente e l'altro.

## Se qualcosa non va
| Problema | Prova così |
|---|---|
| Il tasto "Entra in VR" non c'è | Il browser non ha WebXR: sul Quest usa il browser di Meta |
| Il banco è troppo alto o basso | Tieni premuto il tasto Meta per ricentrare, oppure attiva *Gioco da seduto* |
| Compare "Qui la grafica 3D è spenta" | In Chrome o Edge: Impostazioni → Sistema → attiva "Usa accelerazione grafica quando disponibile", poi riavvia il browser |
| Va a scatti su un PC vecchio | Impostazioni → Grafica → leggera, poi ricarica |
| Voglio cambiare voce, musica o modo di muovermi dal visore | Nel Core, accanto al banco di prova, c'è il pannello Opzioni |
| Non si sente la voce | Tocca una volta la pagina: i browser fanno partire l'audio solo dopo un tocco |
| Voglio ripartire da zero | Risultati → Azzera |

## Comandi da tastiera
Frecce o WASD per muoversi, trascina per guardarti intorno, rotellina per lo zoom, **Invio** conferma, **H** aiuto, **M** scheda della missione, **Esc** chiude i pannelli.
