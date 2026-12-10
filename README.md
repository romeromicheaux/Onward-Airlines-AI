# Onward-Airlines-AI
AI-powered airline passenger recovery, flight rebooking, and machine learning using AWS Bedrock, SageMaker, Python, and Streamlit.

## System architecture

```mermaid
flowchart TD
    A["Passenger request / Flight disruption"] --> B["Python rebooking agent"]
    F["Simulated flight inventory"] --> C["Eligibility and ranking engine"]
    B --> C
    C --> D["AWS Bedrock / Claude Sonnet 4.6"]
    D --> E["Recommendation explanation"]
    C --> E
    E --> H{"Passenger approval?"}
    H -->|No| X["Stop / No booking"]
    H -->|Yes| M["MCP seat verification"]
    F --> M
    M --> V{"Seats verified?"}
    V -->|No| X
    V -->|Yes| K["Simulated booking and confirmation"]
    K --> L["Evaluation and execution log"]
    X --> L
    subgraph ML["Separate machine learning development"]
      S["Synthetic passenger records"] --> R["Local Random Forest training"]
      R --> P["Passenger acceptance model"]
      T["Separate SageMaker-ready dataset"] -.-> Q["Planned AWS SageMaker XGBoost training"]
    end
    U["Streamlit demo"] --> C
    classDef ai fill:#40216b,stroke:#b99aff,color:#fff
    classDef aws fill:#663b12,stroke:#ff9900,color:#fff
    classDef data fill:#123b56,stroke:#38bdf8,color:#fff
    classDef guard fill:#164e3c,stroke:#34d399,color:#fff
    classDef planned fill:#303044,stroke:#a1a1aa,color:#fff,stroke-dasharray:5 5
    class B,E ai
    class D aws
    class F,S,T,R,P data
    class H,M,V,K guard
    class Q planned
```

The main flow depicts the CLI agent. The Streamlit demo shares decision components but does not implement the CLI MCP verification path. The ML experiments are separate from runtime flight selection. SageMaker training was planned, not verified as completed. All inventory and bookings are simulated.
