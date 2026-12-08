# Capacity Score Log

Score di capacita aerobica dei Tempo run, continui o a frazioni (cruise intervals), e delle gare: `CS = (velocita m/s / FC) x minuti efficaci x 100 x C x M_drift`.

- **Cosa misura**: per quanto tempo l'atleta tiene la propria soglia, non la prestazione. Una gara da un'ora e un'ora in soglia: un CS appena piu basso in una gara piu veloce vuol dire qualche minuto in meno in soglia, non una gara peggiore (la prestazione la dicono tempo ed efficienza).
- **Gare**: stessa formula, fonte "Gara". Adrenalina di gara e FC spesso dal polso: un CS di gara si confronta solo con altre gare, non con il trend dei Tempo (deciso con l'atleta il 6/12/2026).
- **Lavoro**: i tratti sotto 6:40/km; riscaldamento, recuperi e defaticamento esclusi. Un blocco continuo, oppure frazioni di almeno 5 minuti con recuperi di al massimo 3 minuti. Serve almeno 20 minuti di lavoro.
- **Minuti efficaci**: continuo, la durata del blocco; a frazioni, lavoro x lavoro / (lavoro + recupero): i recuperi diluiscono il lavoro (convenzione N=1 del 2/12/2026).
- **Passo e FC**: medie di ogni blocco senza i suoi primi 2 minuti, in cui la FC sta ancora salendo (dopo il riscaldamento o dopo il recupero): continuo e frazioni si leggono entrambi a regime.
- **C (controllo del passo)**: quota del lavoro analizzato corsa non piu lenta della fascia Tempo, cioe soglia +12" (passo medio su 30s); in fascia o piu veloce conta tutto (deciso con l'atleta l'8/12/2026). Un Tempo piu lento della fascia non e un Tempo: C crolla e il CS con lui. Piu veloce non si penalizza: oltre la soglia non si regge per 20' e piu, quindi fa da filtro la durata; un Tempo troppo veloce si discute nella review.
- **Fascia del giorno**: ogni seduta si legge con la soglia in vigore quel giorno (`pace.threshold_history` in `.claude/training-zones.yaml`; oggi 6:05-6:25/km), cosi un CS scritto non cambia quando la soglia si aggiorna.
- **M_drift (deriva)**: decoupling passo:FC tra prima e seconda meta del blocco continuo, o tra la prima e l'ultima frazione; 1.0 se <= 5%, altrimenti 1 - (decoupling - 5)/100.
- **Da guardare oltre al CS**: la FC del blocco a parita di passo. Se scende nelle settimane, la capacita aerobica sta migliorando.

## Categorie

| Livello             | CS     | Minuti a soglia | Capacita aerobica                                                                 |
| ------------------- | ------ | --------------- | --------------------------------------------------------------------------------- |
| ~20' in soglia      | 0-35   | 20-22 min       | Il primo blocco continuo alla propria soglia: regge, ma e al limite della durata. |
| 22-28' in soglia    | 35-45  | 22-28 min       | Il blocco si allunga senza perdere passo; la FC resta governabile.                |
| 28-35' in soglia    | 45-60  | 28-35 min       | Mezz'ora alla propria soglia in controllo.                                        |
| 35-45' in soglia    | 60-75  | 35-45 min       | Blocchi lunghi alla propria soglia, con deriva contenuta.                         |
| 45-60' in soglia    | 75-100 | 45-60 min       | Quasi un'ora alla propria soglia: la durata di una gara da un'ora.                |
| Oltre 60' in soglia | >= 100 | > 60 min        | Oltre un'ora alla propria soglia con la FC stabile.                               |

I livelli parlano solo di durata alla propria soglia, mai di prestazione rispetto ad altri. Le durate indicative valgono per circa 1.6-2 punti di CS al minuto: chi e piu efficiente, cioe piu veloce a parita di FC, sale di livello con meno minuti.

## Tempo run e gare

| Data       | Attivita          | Fonte | Lavoro                          | Minuti efficaci | Passo blocco | FC blocco | Fascia    | C (non piu lento) | Decoupling | M_drift | Base | CS   | Livello          |
| ---------- | ----------------- | ----- | ------------------------------- | --------------- | ------------ | --------- | --------- | ----------------- | ---------- | ------- | ---- | ---- | ---------------- |
| 2026-11-08 | Rome 5k           | Gara  | 3 frazioni, 22.4 min (rec. 3.2) | 19.6 min        | 6:10/km      | 168 bpm   | 6:07-6:27 | 94%               | 1.3%       | 1.00    | 31.6 | 29.7 | ~20' in soglia   |
| 2026-12-06 | Best Woman (Race) | Gara  | 2 frazioni, 61.6 min (rec. 0.6) | 61.0 min        | 6:13/km      | 166 bpm   | 6:10-6:30 | 99%               | 2.9%       | 1.00    | 98.4 | 96.9 | 45-60' in soglia |
