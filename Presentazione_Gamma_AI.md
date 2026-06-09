# PRESENTAZIONE PROGETTO ALEX: IL VIRTUAL RACE ENGINEER PER IL SIM RACING

---

## Slide 1: Copertina
* **Titolo Principale**: PROGETTO ALEX
* **Sottotitolo**: Il Futuro dell'Ingegneria di Gara nel Sim Racing - AI e Telemetria in Tempo Reale
* **Visual**: Immagine ad altissimo impatto di una monoposto di F1 in curva, vista posteriore con tracciati di telemetria digitale al neon (blu e rosso) che fluttuano sopra l'asfalto.
* **Descrizione**: Introduzione al sistema rivoluzionario che unisce intelligenza artificiale avanzata e telemetria fisica per creare un ingegnere di pista intelligente, reattivo e interamente vocale.

---

## Slide 2: Il Problema nel Sim Racing Competitivo
* **Titolo**: Il Sovraccarico Cognitivo del Pilota
* **Punti Chiave**:
  * **Velocità Estrema**: Guidare a oltre 300 km/h richiede il 100% dell'attenzione visiva del sim-racer.
  * **Menu Invasivi**: L'interazione con l'MFD (Multi-Functional Display) tramite pulsanti sul volante provoca distrazione e perdita di decimi preziosi.
  * **Mancanza di Supporto**: A differenza dei piloti reali, i sim-racer non hanno un ingegnere dedicato al muretto che analizza i dati per loro in tempo reale.
* **Layout Suggerito**: Split Screen. A sinistra una schermata caotica di menu di gioco e grafici complessi. A destra un pilota visibilmente sotto stress.

---

## Slide 3: La Soluzione - Progetto ALEX
* **Titolo**: L'Ingegnere di Pista AI Sempre Connesso
* **Punti Chiave**:
  * **Ascolto Continuo**: Collegamento radio diretto e vocale ("Stato gomme?", "Quanta benzina ho?").
  * **Analisi Asincrona**: L'AI monitora la fisica dell'auto senza disturbare il pilota, intervenendo solo quando necessario.
  * **Voce Naturale**: Risposte radio realistiche con sintesi vocale premium che simula le comunicazioni di F1 reali.
* **Layout Suggerito**: Grafica bento box con tre elementi chiave: icona microfono (ascolto), icona chip (elaborazione), icona radio/cuffie (consulenza strategica).

---

## Slide 4: Come Funziona - L'Architettura Tecnica
* **Titolo**: Una Pipeline Dati a Bassissima Latenza
* **Flusso dei Dati**:
  1. **Simulatore (F1 24/25)**: Invia pacchetti telemetrici UDP a 60Hz sulla porta locale `20777`.
  2. **Telemetry Harvester & Parser**: Cattura ed estrae le variabili fisiche binarie (freni, gomme, ERS).
  3. **Delta Filter (Filtro Soglie)**: Isola solo i cambiamenti critici (danni o surriscaldamenti).
  4. **Groq AI Strategic Client**: Llama 3.3 70B elabora in millisecondi la migliore tattica.
  5. **Edge-TTS**: Genera l'audio radio trasmesso istantaneamente in cuffia al pilota.
* **Visual**: Diagramma di flusso lineare, pulito e moderno, con frecce illuminate al neon che collegano i vari blocchi.

---

## Slide 5: Il Cuore del Sistema - Delta Filtering & Cooldown
* **Titolo**: Intelligenza Antispam e Controllo delle API
* **Punti Chiave**:
  * **Filtro Intelligente**: Evita di inviare dati ridondanti all'AI. Esegue chiamate solo per variazioni superiori alle soglie:
    * *Temperature pneumatici*: &plusmn;3°C
    * *Usura gomme/cambio*: +1%
    * *Carburante*: -1.0 kg
    * *Danni ali/fondo*: +1%
  * **Cooldown Autoadattivo**: Impedisce che l'AI parli in modo ridondante in curve strette o momenti concitati.
* **Layout Suggerito**: Tabella delle soglie affiancata da un grafico animato che mostra i "dirty events" filtrati rispetto ai pacchetti grezzi.

---

## Slide 6: Interfaccia Vocale & Dialogo Naturale
* **Titolo**: Comunicazione Vocale Hands-Free
* **Punti Chiave**:
  * **Vosk STT (Offline)**: Riconoscimento vocale ultra-leggero eseguito localmente. Zero consumo di banda, latenza minima ed esecuzione anche offline.
  * **Edge-TTS (Online)**: Voce fluida, chiara e priva del classico tono metallico dei vecchi assistenti vocali.
  * **Radio Effect**: Aggiunta di filtri acustici che emulano il rumore bianco e il radiotrasmettitore reale del muretto box per una massima immersione.
* **Visual**: Onde sonore cyber-tecnologiche che si trasformano in onde radio di F1.

---

## Slide 7: Dashboard per il Team (Muretto Box)
* **Titolo**: Interfaccia Web Next.js per la Scuderia
* **Punti Chiave**:
  * **WebSocket Streaming**: Aggiornamento in tempo reale dei parametri sul monitor del team (Speed, RPM, usura, ERS).
  * **Chat Logs**: Trascrizione immediata di tutto ciò che l'ingegnere dice al pilota.
  * **Design Premium**: Stile cyber-neon scuro ad alta leggibilità, ottimizzato per schermi secondari o tablet.
* **Visual**: Mockup di un tablet o schermo desktop con la dashboard Next.js attiva che mostra indicatori di pneumatici colorati in base alla temperatura (verde/rosso) e grafici di velocità.

---

## Slide 8: Strategia di Deployment & Scalabilità
* **Titolo**: Installazione Rig-Nativa o Containerizzata
* **Punti Chiave**:
  * **Sim Rig Deployment (Nativo)**: Esecuzione tramite PowerShell locale, richiede solo l'installazione di Python 3.12 e Vosk small model.
  * **Dockerized Infrastructure**: File `docker-compose.yml` preconfigurato per avviare backend e dashboard in container separati.
  * **Basso Impatto CPU**: Meno del 2% di uso CPU sul rig di guida, preservando tutti i fotogrammi al secondo (FPS) del simulatore di gioco.
* **Layout Suggerito**: Due card affiancate. Sinistra: "Nativa Windows (Semplice & Veloce)". Destra: "Container Docker (Per Team ed Esport)".

---

## Slide 9: Roadmap di Sviluppo Futuro
* **Titolo**: Il Futuro del Virtual Race Engineer
* **Punti Chiave**:
  * **Local LLM Integration**: Supporto per Ollama per eseguire l'intera pipeline AI localmente a latenza zero assoluta.
  * **Multi-Sim Simulator support**: Estensione dei pacchetti binari a simulatori come iRacing, Assetto Corsa Competizione e rFactor.
  * **Post-Race AI Analytics**: Report automatici in PDF con suggerimenti su traiettorie, gestione freni e consumo carburante analizzati dall'AI a fine gara.
* **Visual**: Timeline orizzontale minimalista con icone al neon per ogni milestone.

---

## Slide 10: Conclusioni & Call to Action
* **Titolo**: Porta la tua Guida al Livello Successivo
* **Punti Chiave**:
  * **Focus Assoluto**: Mantieni gli occhi sulla pista e le mani sul volante.
  * **Decisioni Più Veloci**: Ricevi la strategia vincente esattamente quando serve.
  * **Efficienza AI**: Tecnologia avanzata di caching e filtraggio.
* **Frase Forte**: "ALEX non è solo un assistente vocale. È il tuo ingegnere di pista personale. Parla. Guida. Vinci."
* **Visual**: Il logo di Progetto ALEX lucido su fibra di carbonio scura.
