# Energy-RAG

Et RAG-system (Retrieval-Augmented Generation), der besvarer spørgsmål om det danske energisystem ud fra offentlige rapporter fra Energinet og Energistyrelsen. Svarene skrives af Claude og indeholder kildehenvisninger til filnavn og sidetal.

Projektet er bygget uden RAG-frameworks som LangChain. Hvert trin er skrevet i ren Python, så det er tydeligt, hvad der sker fra PDF til svar.

**Prøv det:** [energy-rag-api.wonderfulstone-3e7a1746.northeurope.azurecontainerapps.io/docs](https://energy-rag-api.wonderfulstone-3e7a1746.northeurope.azurecontainerapps.io/docs)

Klik på `GET /ask`, derefter *Try it out*, skriv et spørgsmål og klik *Execute*. Appen slukker, når den ikke bruges, så det første svar efter en pause kan tage op til et par minutter.

## Eksempel

**Spørgsmål:** Hvad er den forventede gennemsnitlige elpris i DK1 i 2030?

**Svar:** Ifølge konteksten er den forventede gennemsnitlige elpris i DK1 i 2030 570 DKK/MWh (i 2026-priser). (Kilde: Systemudvikling.pdf, side 7)

## Sådan virker det

**Klargøring (køres én gang):**

```
PDF'er → tekstudtræk → rensning → chunking → embeddings → gemt på disk
```

**Når der stilles et spørgsmål:**

```
Spørgsmål → embedding → cosine similarity mod alle chunks → top 10 chunks → Claude → svar med kilder
```

## Teknologi

| Komponent | Valg | Begrundelse |
|---|---|---|
| PDF-læsning | PyMuPDF | Udtrækker tekst side for side, så sidetal kan bevares til kildehenvisninger |
| Embeddings | `paraphrase-multilingual-MiniLM-L12-v2` (Sentence Transformers) | Understøtter dansk, kører lokalt og er gratis |
| Søgning | NumPy og cosine similarity | Med under 1.000 chunks er det hurtigt nok uden en vektordatabase |
| Generering | Claude Haiku 4.5 (Anthropic API) | Hurtig og billig, og følger instruktioner om kun at bruge den givne kontekst |
| API | FastAPI | Gør systemet tilgængeligt for andre programmer og giver automatisk dokumentation |
| Container | Docker | Pakker projektet med Python og alle biblioteker, så det kører ens på enhver maskine |
| Hosting | Azure Container Apps | Kører containeren i skyen og slukker den, når den ikke bruges |

## Data

7 offentlige PDF-dokumenter, i alt 125 sider:

- **Energinet:** Langsigtet udviklingsplan 2024 og Redegørelse for elforsyningssikkerhed 2025 og 2026
- **Energistyrelsen:** Fire notater fra Analyseforudsætninger til Energinet (AF25 og AF26)

## Evaluering

Søgningen er evalueret på 10 spørgsmål med kendt facit. Til hvert spørgsmål er det noteret, hvilket dokument svaret står i. 8 af spørgsmålene handler om konkrete fakta, for eksempel tal og planlægningsmål, så der ikke er tvivl om det rigtige svar.

To mål bruges:

- **Recall@5:** Er det rigtige dokument blandt de 5 første resultater?
- **MRR (Mean Reciprocal Rank):** Hvor højt ligger det første rigtige resultat? Plads 1 giver 1, plads 2 giver 0,5, plads 4 giver 0,25 og så videre.

Recall@5 gav 1,0 for alle konfigurationer i starten og kunne derfor ikke skelne mellem dem. MRR blev derfor det primære mål.

### Eksperiment: chunk-størrelse

| Chunk-størrelse (ord) | Overlap (ord) | Antal chunks | Recall@5 | MRR |
|---:|---:|---:|---:|---:|
| 50 | 10 | 949 | 1,0 | **0,77** |
| 100 | 20 | 495 | 1,0 | 0,65 |
| 150 | 30 | 351 | 0,9 | 0,62 |

Mindre chunks gav den bedste søgning på faktaspørgsmål. En embedding repræsenterer betydningen af hele tekststykket, så et konkret tal fylder mere i et kort stykke end i et langt stykke, der også handler om andre ting.

Ulempen viste sig på brede spørgsmål. Med 5 chunks af 50 ord fik Claude for lidt kontekst og gav et snævert svar. Derfor bruges 50 ord til søgningen, men der hentes 10 chunks til generering i stedet for 5. Evalueringen bruger fortsat top 5, så tallene kan sammenlignes.

## Kendte begrænsninger

- **Lille evalueringssæt.** 10 spørgsmål er for få til sikre konklusioner. Én placering mere eller mindre flytter MRR med omkring 0,05.
- **Facit på dokumentniveau.** Evalueringen tjekker, om det rigtige dokument findes, ikke om den rigtige side eller passage findes.
- **Tabeller.** Tabeller i PDF'erne bliver til flad tekst, som er sværere at søge i.
- **Kildehenvisninger.** Stikprøver viser, at Claude nogle gange retter stavemåden i filnavne og i enkelte tilfælde sætter den forkerte kilde på en korrekt oplysning. Et næste skridt kunne være at returnere de anvendte tekststykker sammen med svaret, så brugeren selv kan tjekke dem.
- **Chunking ignorerer struktur.** Teksten deles efter antal ord inden for hver side, ikke efter afsnit eller overskrifter.
- **Opstartstid i skyen.** Appen skalerer ned til nul, når den ikke bruges. Ved næste forespørgsel skal containeren starte og indlæse embedding-modellen igen.

## Kør projektet

1. Opret et virtuelt miljø og installer pakkerne:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. Opret en `.env`-fil i projektets rodmappe med din Anthropic API-nøgle:

```
ANTHROPIC_API_KEY=din-nøgle-her
```

3. Kør scripts fra projektets rodmappe i denne rækkefølge:

```
python src/ingestion.py
python src/preprocessing.py
python src/chunking.py
python src/generation.py
```

Embeddings beregnes automatisk første gang, hvis de ikke allerede findes. Spørgsmålet ændres i variablen `question` i `src/generation.py`.

4. Evaluer søgningen:

```
python src/evaluation.py
```

Chunk-størrelsen sættes i både `src/chunking.py` og `src/embedding.py`, og de to skal matche.

### Start API'et

```
uvicorn api:app --app-dir src
```

Åbn http://127.0.0.1:8000/docs for at stille spørgsmål via browseren.

### Kør med Docker

```
docker build -t energy-rag .
docker run --env-file .env -p 8000:8000 energy-rag
```

API-nøglen gives til containeren, når den startes, og bliver ikke bygget ind i image'et.

### Deploy til Azure Container Apps

Containeren bygges lokalt, sendes til Azure Container Registry og køres i Azure Container Apps. API-nøglen gemmes som en hemmelighed i Azure.

```
az acr login --name <registry>
docker tag energy-rag <registry>.azurecr.io/energy-rag:v1
docker push <registry>.azurecr.io/energy-rag:v1

az containerapp create --name energy-rag-api --resource-group <resource-group> --environment <environment> --image <registry>.azurecr.io/energy-rag:v1 --registry-server <registry>.azurecr.io --target-port 8000 --ingress external --cpu 1.0 --memory 2.0Gi --min-replicas 0 --max-replicas 1 --secrets anthropic-key=<api-nøgle> --env-vars ANTHROPIC_API_KEY=secretref:anthropic-key
```

## Projektstruktur

```
Energy-RAG/
├── data/
│   ├── raw/                  # Original-PDF'er
│   └── processed/            # Sider, chunks, embeddings og evalueringsspørgsmål
├── src/
│   ├── ingestion.py          # Læser PDF'er side for side
│   ├── preprocessing.py      # Renser teksten
│   ├── chunking.py           # Deler teksten i chunks
│   ├── embedding.py          # Laver embeddings og finder relevante chunks
│   ├── generation.py         # Sender spørgsmål og kontekst til Claude
│   ├── evaluation.py         # Måler Recall@5 og MRR
│   └── api.py                # FastAPI-endpoint
├── Dockerfile
└── requirements.txt
```