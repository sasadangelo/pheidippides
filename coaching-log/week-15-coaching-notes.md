# Week 15 Coaching Notes
**Data:** 2 dicembre 2026 (mercoledì, S14 del piano: scarico verso la Best Woman 10K del 6/12)

## Tema: oltre i 20' di Tempo, e come misurare la capacità aerobica

### Cosa chiede l'atleta
- Daniels fissa a ~20' il blocco continuo al passo T: per crescere oltre servono i cruise intervals. Ma come si misura allora la capacità aerobica, se dopo il recupero ogni frazione riparte da una FC più bassa?
- Osservazione dell'atleta: anche il primo blocco ha la sua rampa, dopo il riscaldamento; ogni blocco parte "da sotto", quindi vanno trattati tutti allo stesso modo.

### Lettura
- Il tetto dei 20' vale per il **passo T preciso**, non per il lavoro di soglia: oltre si va a frazioni (cruise intervals) o un po' più piano (Tempo sotto soglia). Oggi il continuo è a ~19' (Tempo 3000 m di S13): resta il gradino dei 20' (~3200 m), poi le frazioni.
- Il CS esistente contava solo blocchi continui di almeno 20', ma la sua scala arriva a 45-60': col tetto di Daniels non sarebbe mai salito.
- La FC più bassa all'inizio pesa solo nei primi 1-2' di ogni blocco. Dopo 1' di jog la FC scende a ~155, non ai ~139 del dopo-riscaldamento: la rampa più lunga è quella della prima frazione.
- Il rischio vero è il confronto cruise contro continuo: senza scarto il cruise ha 3-4 rampe, FC media più bassa, efficienza gonfiata, CS "gratis".

### Decisione (2/12, con l'atleta)
CS esteso ai cruise intervals (`calculate_capacity_score.py`, risultati in `running-metrics-log/capacity-score.md`):
- **Lavoro**: un blocco continuo, oppure frazioni di almeno 5' con recuperi di al massimo 3'. Almeno 20' di lavoro.
- **Ogni blocco, continuo o frazione, si legge senza i suoi primi 2'**: passo e FC solo a regime.
- **Minuti efficaci**: continuo = durata del blocco; frazioni = lavoro × lavoro ÷ (lavoro + recupero). Es. 3×8' con 1' → 24 × 24/27 = 21.3'. Convenzione N=1, non legge fisiologica.
- **Deriva**: continuo, prima metà contro seconda; frazioni, parte stabile della prima contro quella dell'ultima. È il segnale di capacità aerobica: se l'ultima frazione chiude alla FC della prima, la soglia regge a lungo.
- Esempi: 3×8' a 6:20 con 1' e FC 164 → CS ≈ 34; Tempo 3000 m di S13 (19', 6:22, FC ~165) → ≈ 30.

### E un Tempo più lungo ma più lento? (2/12, con l'atleta)
- Rallentando, passo e FC scendono insieme e l'efficienza resta quasi uguale (lungo S13: 6:56 a 150 → 1.60; Tempo S13: 6:22 a 165 → 1.59). Il CS premierebbe solo i minuti: 40' a 6:40 sembrerebbe "soglia avanzata".
- **Deciso: niente Tempo troppo lenti, né nel piano né nel CS.** Il Tempo sta nella fascia soglia -8"/+12" (oggi 6:10-6:30); oltre i 20' si allunga con i cruise intervals, non rallentando. Un blocco più lungo può cedere qualche secondo, ma resta in fascia.
- Nel CS la fascia ora segue la soglia di `training-zones.yaml`: se la soglia migliora, la fascia si sposta da sola. Un "Tempo" fuori fascia ha C ≈ 0 e quindi CS ≈ 0.

### Il confronto si fa solo con il CS (2/12, con l'atleta)
- Il **3500 m** sarà l'ultimo Tempo continuo: ~22' a 6:20-6:30 (centro 6:25), il primo CS vero. Poi la soglia si allena a cruise intervals.
- **Nessun test continuo per mesociclo**: in carico sarebbe sottoallenante, e nello scarico l'atleta non vuole Tempo. Niente nemmeno cruise "standard".
- **Il CS è l'unico elemento di confronto**, con il passo a parità di FC e le gare come contesto. Perché funzioni:
  - stessa fonte di FC in tutte le sedute di soglia (il CS dipende dalla FC: polso e fascia H9 non si mescolano);
  - si legge il trend su 2-3 sedute, non il singolo valore;
  - FC non valida (artefatto, fascia guasta come il 20/11) → la seduta non ha CS, non si stima.

### Quando si usa
Nella pianificazione del prossimo macrociclo, dopo la 10K del 6/12.

## Tema: raffreddore leggero prima della 10K (4/12)

- **Cosa**: naso che cola leggermente dal 3/12, dopo lo shakeout in una mattina fredda al parco. Niente febbre, niente sintomi sotto il collo. FC a riposo e HRV fino al 3/12 nella norma (HRV in salita); notte 3→4 senza orologio.
- **Decisione**: si corre domenica, con il check della mattina. Non si corre con febbre, brividi, tosse di petto, dolori muscolari, stanchezza insolita o mal d'orecchio. Con naso peggiorato o FC notturna sopra 60-62 si corre il piano minimo (7:00 poi 6:30, FC max 163, niente accelerazione dal km 7). Sync prima di decidere, dormendo con l'orologio.
- **Dopo**: la prima forza del 7/12 solo se nulla è sceso sotto il collo. Gli episodi alle vie aeree sono ricorrenti: annotare inizio, durata e se scendono sul petto.

## Check della mattina della gara (6/12)

- **Dati**: FC a riposo 56 (fascia 52-57), HRV 44 (sotto la fascia 47-54, di poco), sonno 51. Il 5/12 l'atleta ha lavorato tutto il giorno per sostituire la serratura di un'inferriata, smontando e sollevando un'inferriata molto pesante: carico di forza non pianificato su braccia, spalle e schiena, che spiega HRV e sonno.
- **Sintomi**: naso normale, niente sotto il collo; schiena e gambe normali.
- **Decisione**: piano normale, con i controlli al km 5 (FC >165 → -5"/km) e al km 7 (6:15 solo con FC ≤165) presi alla lettera. Passaggio al piano minimo (7:00 poi 6:30, FC max 163) se nel riscaldamento schiena o gambe sono rigide.
- **Meteo alle 9**: sereno, 7 °C (percepiti 4), vento 10 km/h; canottiera + maglietta tecnica, pantaloncini, guanti leggeri, vecchio strato fino al via.

## Lezione dalla Best Woman 10K (6/12)

- **Cosa**: strategia progressiva (km 1-2 a 6:50-7:00, soglia solo negli ultimi 3 km), scritta per evitare il crollo della Race for the Cure di maggio. L'atleta è partito a 5:55, si è assestato a 6:10-6:15 e ha corso **10 km in soglia in controllo** (6:13/km, decoupling 2.6%, RPE 4, chiacchierando), chiudendo in 1:02:24 contro un bersaglio di ~1:05.
- **Lettura**: la soglia dell'atleta regge molto oltre i 3 km provati nel Tempo; il limite stimato dalla durata del lungo (7-8.5 km) era troppo prudente. Ma resta una scommessa vinta: la regola "dentro il lavoro provato" non cambia, cambia la stima di cosa il lavoro provato permette.
- **Per le prossime gare**: (1) dare più peso ai Tempo lunghi e al decoupling che alla sola lunghezza del lungo; (2) la partenza "da lungo" a 6:50-7:00 non è realistica per l'atleta in griglia: meglio una partenza appena sotto soglia (~6:25) con i controlli FC; (3) la FC al polso nel km 1 al freddo legge bassa: i controlli del km 1 vanno su passo e potenza.

