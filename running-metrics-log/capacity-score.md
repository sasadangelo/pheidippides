# Capacity Score Log

Score di capacita aerobica dei Tempo run, continui o a frazioni (cruise intervals), e delle gare: `CS = (velocita m/s / FC) x minuti efficaci x 100 x C x M_drift`.

- **Gare**: stessa formula, fonte "Gara". Adrenalina di gara e FC spesso dal polso: un CS di gara si confronta solo con altre gare, non con il trend dei Tempo (deciso con l'atleta il 6/12/2026).
- **Lavoro**: i tratti sotto 6:40/km; riscaldamento, recuperi e defaticamento esclusi. Un blocco continuo, oppure frazioni di almeno 5 minuti con recuperi di al massimo 3 minuti. Serve almeno 20 minuti di lavoro.
- **Minuti efficaci**: continuo, la durata del blocco; a frazioni, lavoro x lavoro / (lavoro + recupero): i recuperi diluiscono il lavoro (convenzione N=1 del 2/12/2026).
- **Passo e FC**: medie di ogni blocco senza i suoi primi 2 minuti, in cui la FC sta ancora salendo (dopo il riscaldamento o dopo il recupero): continuo e frazioni si leggono entrambi a regime.
- **C (controllo del passo)**: quota del lavoro analizzato corsa nella fascia Tempo 6:10-6:30/km, cioe soglia -8"/+12" (passo medio su 30s). Un Tempo piu lento della fascia non e un Tempo: C crolla e il CS con lui.
- **M_drift (deriva)**: decoupling passo:FC tra prima e seconda meta del blocco continuo, o tra la prima e l'ultima frazione; 1.0 se <= 5%, altrimenti 1 - (decoupling - 5)/100.
- **Da guardare oltre al CS**: la FC del blocco a parita di passo. Se scende nelle settimane, la capacita aerobica sta migliorando.

## Categorie

| Livello            | CS     | Minuti a soglia | Capacita aerobica                                                             |
| ------------------ | ------ | --------------- | ----------------------------------------------------------------------------- |
| Soglia iniziale    | 0-35   | 20-22 min       | Primo blocco continuo a soglia: lo sforzo regge, ma e al limite della durata. |
| Soglia in crescita | 35-45  | 22-28 min       | Il blocco si allunga senza crollare di passo; la FC resta governabile.        |
| Soglia consolidata | 45-60  | 28-35 min       | Mezz'ora a soglia in controllo: la base del Tempo classico da 10K.            |
| Soglia avanzata    | 60-75  | 35-45 min       | Blocchi lunghi con deriva contenuta: capacita aerobica da 10K forte o mezza.  |
| Soglia esperta     | 75-100 | 45-60 min       | Quasi un'ora vicino alla soglia: livello da mezza maratona competitiva.       |
| Elite              | >= 100 | > 60 min        | Oltre l'ora a soglia con FC stabile: ritmo gara da mezza di alto livello.     |

Le durate indicative valgono per circa 1.6-2 punti di CS al minuto: chi e piu efficiente, cioe piu veloce a parita di FC, sale di livello con meno minuti.

## Tempo run e gare

| Data       | Attivita          | Fonte | Lavoro                          | Minuti efficaci | Passo blocco | FC blocco | C (in fascia) | Decoupling | M_drift | Base | CS   | Livello         |
| ---------- | ----------------- | ----- | ------------------------------- | --------------- | ------------ | --------- | ------------- | ---------- | ------- | ---- | ---- | --------------- |
| 2026-11-08 | Rome 5k           | Gara  | 3 frazioni, 22.4 min (rec. 3.2) | 19.6 min        | 6:10/km      | 168 bpm   | 60%           | 1.3%       | 1.00    | 31.6 | 19.0 | Soglia iniziale |
| 2026-12-06 | Best Woman (Race) | Gara  | 2 frazioni, 61.6 min (rec. 0.6) | 61.0 min        | 6:13/km      | 166 bpm   | 65%           | 2.9%       | 1.00    | 98.4 | 64.3 | Soglia avanzata |
