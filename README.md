# Pheidippides 🏃 — Il coach di corsa AI, dentro Claude Code

<p align="center">
  <img src="docs/icon.png" alt="Pheidippides, AI running coach: un giovane corridore greco con la corona d'alloro, i sandali alati e una cuffia con microfono" width="280">
</p>

Pheidippides è una squadra di coach AI (corsa, salute, sonno, nutrizione, ORL) che mi accompagna negli allenamenti di corsa con un obiettivo preciso: **migliorare la mia salute**. Le gare vengono dopo, come soddisfazioni in più.

Il progetto gira su [Claude Code](https://claude.com/claude-code). Ogni coach è un agente con il suo ruolo e i suoi dati; i dati arrivano da Garmin Connect, da diari in markdown e dalle mie note dopo ogni seduta.

<p align="center">
  <a href="https://code.claude.com"><img src="https://img.shields.io/badge/Claude%20Code-agenti%20e%20skill-D97757?style=flat-square" alt="Claude Code"></a>
  <a href="https://connect.garmin.com"><img src="https://img.shields.io/badge/Garmin-Connect-007CC3?style=flat-square&logo=garmin&logoColor=white" alt="Garmin Connect"></a>
  <a href=".claude/skills/platform-sync/requirements.txt"><img src="https://img.shields.io/badge/python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+"></a>
  <a href="teoria/README.md"><img src="https://img.shields.io/badge/teoria-18%20capitoli-b8932a?style=flat-square" alt="Teoria: 18 capitoli"></a>
</p>

<p align="center">
  <a href="#da-dove-partire">Da dove partire</a> ·
  <a href="#i-coach">I coach</a> ·
  <a href="#gli-strumenti">Gli strumenti</a> ·
  <a href="#come-si-usa">Come si usa</a> ·
  <a href="#la-teoria">La teoria</a> ·
  <a href="https://sasadangelo.github.io/pheidippides/">Sito</a>
</p>

> **Prima la salute, poi la prestazione.** Quando salute e prestazione sono in conflitto, vince sempre la salute.

### Perché Pheidippides
Nel 490 a.C. Fidippide (Pheidippides in inglese) corse da Maratona ad Atene per annunciare la vittoria, e secondo la leggenda morì appena arrivato. È il mito da cui nasce la maratona, e anche un promemoria: questo coach fa l'opposto. Costruisce la base con calma, cresce **una cosa alla volta** e si ferma prima che il corpo lo chieda, perché l'obiettivo è correre a lungo, per anni.

## Da dove partire

| | |
|---|---|
| 🏃 **Il piano attuale** | [training-plan.md](training-plan.md): Roma 5K (8 novembre 2026) + Best Woman 10K (6 dicembre 2026), 14 settimane |
| 🎯 **Gli obiettivi a lungo termine** | [season-plan.md](season-plan.md): dal 5K sotto 30' alla mezza maratona, con probabilità stimate e tetti realistici |
| 📊 **La dashboard** | [Training Plan (Period 1) · Dashboard](https://sasadangelo.github.io/pheidippides/dashboard.html), con dentro i [progressi per tipo di seduta](https://sasadangelo.github.io/pheidippides/progressi.html), e il [piano settimana per settimana](https://sasadangelo.github.io/pheidippides/piano-p1.html), pubblicati sul sito ([sorgenti in docs/](docs/)): volume, sedute, ritmi, resistenza aerobica, profilo mensile, carico di allenamento |
| 📚 **Teoria e appunti** | [teoria/](teoria/README.md): quello che imparo, usando me stesso come cavia (esperimento N=1) |

## I coach

Il running coach è l'agente principale ([AGENTS.md](AGENTS.md), caricato da `CLAUDE.md`), con i modi operativi nella sua skill. L'health coach ([.claude/skills/health-coach/](.claude/skills/health-coach/), modi: recupero, sonno, nutrizione, dolori) e lo strength coach ([.claude/skills/strength-coach/](.claude/skills/strength-coach/), modi: test mensile, piano di forza, revisione della seduta) hanno ciascuno la sua skill e girano ciascuno nel suo subagent ([.claude/agents/](.claude/agents/)). Anche il sync con le piattaforme gira in un subagent ([.claude/agents/platform-sync.md](.claude/agents/platform-sync.md)). Si attivano con un comando o semplicemente parlando.

| Coach | Di cosa si occupa | Come si attiva |
|---|---|---|
| 🏃 **Running coach** | onboarding, piano stagionale e piano del macrociclo (5K, 10K, mezza, maratona), parere dopo ogni seduta, revisione settimanale, adattamento del piano, gare (strategia, controllo della mattina, analisi e recupero), aggiornamento delle dashboard | `/running-coach`, "come è andata la settimana?", "strategia di gara" |
| ❤️ **Health coach** | recupero e benessere (FC a riposo, HRV, sintomi, se rallentare), sonno e come incide sull'allenamento, nutrizione (valutazione iniziale, piano calorico e di macronutrienti, diario alimentare, peso, mantenimento), dolori e fastidi (semaforo, diario dei dolori) | `/health-coach`, "come sto recuperando?", "come ho dormito?", "ho mangiato...", "mi fa male..." |
| 💪 **Strength coach** | forza (calisthenics, manubri, sbarre al parco), mobilità, propriocezione e stretching: test mensile con indici FS e MCS, piano delle sedute intorno alla corsa, revisione delle sedute, allenamenti di forza sull'orologio | `/strength-coach`, "prepara la forza", "test mensile" |

## Gli strumenti

| Skill | Cosa fa |
|---|---|
| [platform-sync](.claude/skills/platform-sync/SKILL.md) | gira nel suo subagent e restituisce solo un riassunto; da Garmin Connect ([garmin.md](.claude/skills/platform-sync/references/garmin.md)) scarica le corse in [training-log/](training-log/) (una pagina per settimana, con giri, corsa/cammino, FC, IF/TSS), la salute giornaliera in [health-log/daily-health.md](health-log/daily-health.md) e calcola tutte le metriche; carica gli allenamenti sull'orologio |

### Le metriche calcolate
Dai dati Garmin, a ogni sincronizzazione:

| Metrica | Cosa misura | Log |
|---|---|---|
| Zone FC (Karvonen) | zone aggiornate con la FC a riposo degli ultimi 7 giorni | [heart-rate-zones.md](running-metrics-log/heart-rate-zones.md) |
| Decoupling | tenuta aerobica del lungo (deriva FC/passo) | [aerobic-decoupling.md](running-metrics-log/aerobic-decoupling.md) |
| Endurance Score (ES) | resistenza aerobica dei lunghi | [endurance-score.md](running-metrics-log/endurance-score.md) |
| Capacity Score (CS) | tenuta alla soglia nei Tempo continui ≥20' | [capacity-score.md](running-metrics-log/capacity-score.md) |
| VO2max stimato | dalla relazione FC/passo (ACSM + Swain) | [vo2max.md](running-metrics-log/vo2max.md) |
| Passo di soglia | dai Tempo e dalle gare (Friel, VDOT di Daniels) | [threshold.md](running-metrics-log/threshold.md) |
| Economia di corsa | EF, meccanica (M) e RES nei lunghi | [running-economy.md](running-metrics-log/running-economy.md) |
| CTL / ATL / TSB | forma, fatica e freschezza (modello di Banister) | [training-load.md](running-metrics-log/training-load.md) |
| Profilo mensile | tutte le metriche come indice, con un radar | [monthly-profile.md](running-metrics-log/monthly-profile.md) |

Le metriche si dividono in **decisionali** (FC, decoupling, fascia plantare, sonno, FC a riposo e HRV, regolarità delle ripetute), che guidano il piano, e **di laboratorio** (le altre), da leggere come trend su 4-8 settimane e mai come base per decidere la seduta di domani.

## Struttura del progetto

```
pheidippides/                   # il progetto
├── AGENTS.md                   # il running coach (agente principale); CLAUDE.md lo importa
├── athlete-profile.md          # il profilo dell'atleta
├── season-plan.md              # obiettivi, gare e macrocicli della stagione
├── training-plan.md            # il macrociclo in corso
├── docs/                       # il sito (GitHub Pages): logo, dashboard e progressi
├── training-log/               # una pagina per settimana (da Garmin)
├── coaching-log/               # le note del coach, settimana per settimana
├── health-log/                 # salute giornaliera, diario dei dolori
├── strength-log/               # piano di forza e mobilità, test mensile, diario delle sedute
├── running-metrics-log/        # metriche di corsa: soglia, VO2max, economia, ES, CS, carico, zone FC, profilo mensile
├── nutrition-log/              # profilo, misure, diario alimentare
├── teoria/                     # appunti di teoria (esperimento N=1)
└── .claude/
    ├── agents/                 # subagent: platform-sync, health-coach, strength-coach
    ├── skills/                 # running-coach (con i piani), platform-sync (script Garmin), dashboard
    ├── scripts/                # zone FC, carico di allenamento
    └── training-zones.yaml     # FC max, FC a riposo, FC e passo di soglia
```

## Come si usa

**Setup (una volta):**
```bash
pip install -r .claude/skills/platform-sync/requirements.txt
cp .claude/skills/platform-sync/.env.example .claude/skills/platform-sync/.env
# poi inserire GARMIN_EMAIL e GARMIN_PASSWORD nel file .env
```

**Il ciclo di ogni settimana**, in Claude Code:
1. `/platform-sync` dopo ogni corsa: scarica i dati, aggiorna zone e metriche.
2. Il **running coach** dà un parere sulla seduta; a fine settimana `/running-coach` per la revisione completa.
3. Quando serve, gli altri coach: sonno, salute, nutrizione, ORL.
4. "aggiorna la dashboard" per vedere il quadro d'insieme (lo fa anche il coach dopo ogni revisione).

## La teoria

Nella cartella [teoria/](teoria/README.md) raccolgo quello che imparo strada facendo, con un metodo preciso: **il principio, cosa dice la scienza, cosa è successo a me, cosa vale per tutti**. Le osservazioni nascono nel [registro degli esperimenti](teoria/esperimenti.md) e diventano capitoli quando sono solide:

1. [Gli ingredienti del successo](teoria/01-ingredienti-del-successo.md)
2. [I principi dell'allenamento](teoria/02-principi-allenamento.md)
3. [Da dove viene l'energia (e perché conviene partire piano)](teoria/03-energia-partire-piano.md)
4. [Le scuole di pensiero](teoria/04-scuole-di-pensiero.md)
5. [Ritmi, zone e sedute](teoria/05-ritmi-zone-sedute.md)
6. [La struttura di una seduta](teoria/06-struttura-seduta.md)
7. [La corsa lenta](teoria/07-corsa-lenta.md)
8. [Mobilità e propriocezione](teoria/08-mobilita-propriocezione.md)
9. [Lo stretching](teoria/09-stretching.md)
10. [Gli esercizi di stretching post corsa](teoria/10-esercizi-stretching-post-corsa.md)
    - 10b. [Gli esercizi di stretching sul tappetino](teoria/10b-esercizi-stretching-tappetino.md)
11. [Gli allunghi](teoria/11-allunghi.md)
12. [Le ripetute brevi (R)](teoria/12-ripetute-brevi.md)
13. [Le ripetute lunghe (I)](teoria/13-ripetute-lunghe.md)
14. [La corsa in soglia](teoria/14-corsa-soglia.md)
15. [Il VDOT: un numero per gare e ritmi](teoria/15-vdot.md)
16. [La periodizzazione: dalla seduta alla stagione](teoria/16-periodizzazione.md)
17. [Le andature (drills)](teoria/17-drills.md)
18. [La forza per il runner](teoria/18-forza.md)

## Avvertenza

Questo è un progetto personale. I coach sono strumenti AI, non medici: stime e metriche hanno margini di errore, e sintomi come dolore persistente, palpitazioni, capogiri o fastidio al petto vanno sempre valutati da un professionista.
