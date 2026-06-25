# Architecture

```mermaid
flowchart LR
    A["SOW Interaction Form"] --> B["Client Script (Debounced)"]
    B --> C["Script Include / Ajax Proxy"]
    C --> D["FastAPI /recommend"]
    D --> E["Embedding Service (SentenceTransformer)"]
    E --> F["ChromaDB Vector Search"]
    F --> G["Top-5 Similar Closed Tickets"]
    G --> H["LLM Recommendation Layer"]
    H --> D
    D --> C
    C --> A
    I["Indexer Job (Closed Interaction + Incident)"] --> E
    I --> F
    A --> J["Feedback thumbs up/down"]
    J --> C
    C --> K["FastAPI /feedback"]
```

## Design notes
- Closed/resolved tickets only for training corpus.
- Vector index stores normalized ticket text + metadata.
- Real-time endpoint is cache-backed and API key protected.
- Feedback endpoint allows continuous quality tuning.
