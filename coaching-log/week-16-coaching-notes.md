# Week 16 Coaching Notes
**Data:** 8 dicembre 2026 (martedì, S15 del piano: transizione dopo la Best Woman 10K)

## Tema: cosa misura il Capacity Score (8/12)

### Cosa dice l'atleta
- Dopo il sync dell'8/12 la Best Woman risulta CS 79.8, "Soglia esperta": per una 10K in più di un'ora è eccessivo. "Allora chi la corre in 30' cos'è?"
- Il CS non è una metrica di prestazione ma di quanti minuti si sta in soglia: se ci si sta più a lungo (in fascia o un po' più veloci), è giusto che il CS salga.

### Lettura
- CS = (velocità ÷ FC) × minuti efficaci × 100 × C × M_drift. I minuti compensano la velocità: chi corre la 10K in 30' fa una base di ~97, come la Best Woman (~98). A parità di durata (61', una mezza) farebbe ~207. Il CS misura per quanto si tiene la propria soglia, non quanto si vale.
- Il 64.3 del 6/12 era diventato 79.8 perché lo script usava la soglia di oggi (6:13, ricavata dalla stessa gara) per tutte le sedute: i valori cambiavano all'indietro e la gara si giudicava contro una soglia nata da lei.
- C a due lati penalizzava anche il passo più veloce: Fregene in 1h a 6:00 sarebbe uscita con CS ~10, "la gara migliore con il CS peggiore". Un CS appena più basso in una gara più veloce (meno minuti in soglia) è invece coerente: la prestazione la dicono tempo ed efficienza (Best Woman 0.97 m/min per battito; Fregene a 6:00 e FC 167 ≈ 1.00).
- Sul lato veloce non serve un limite: oltre la soglia non si reggono 20' e più, la durata fa da filtro. Un Tempo troppo veloce si discute nella review della seduta.

### Decisione (8/12, con l'atleta)
1. **C penalizza solo il passo più lento della fascia** (soglia +12"); in fascia o più veloce conta tutto, gare comprese.
2. **Fascia del giorno**: ogni seduta si legge con la soglia in vigore quel giorno (`pace.threshold_history` in `.claude/training-zones.yaml`: 6:04 dal 24/8, 6:15 dal 18/10, 6:18 dal 2/12, 6:13 dal 7/12; la Best Woman ha corso con la fascia 6:10-6:30). Un CS scritto non cambia più quando la soglia si aggiorna. A ogni cambio di soglia si aggiunge una riga.
3. **Livelli solo di durata**: "~20' in soglia", "22-28'", "28-35'", "35-45'", "45-60'", "oltre 60'", senza paragoni ("mezza competitiva", "Elite").
- Le gare restano nel CS, confrontate solo con altre gare (decisione del 6/12), con tempo, efficienza e decoupling accanto.
