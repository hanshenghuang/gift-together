
<div align="center">

# 🎁 GiftTogether

### Different ideas. One meaningful gift.

An intelligent group gifting platform that combines personalized recommendations, collaborative voting, and budget pooling to help friends find the perfect gift together.

**UC Berkeley | Walmart Case Competition 2026**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)

[Overview](#overview) •
[Features](#key-features) •
[How It Works](#how-it-works) •
[Recommendation Engine](#recommendation-engine) •
[Getting Started](#getting-started)

</div>

---

## Overview

Finding the right gift is challenging. Finding one that everyone agrees on is even harder.

GiftTogether transforms gift shopping from an individual search into a collaborative decision-making experience. By combining the knowledge, preferences, and budgets of multiple gift-givers, our platform helps groups discover meaningful gifts, reach a consensus, and allocate costs.

> Traditional group gifting is about sharing the cost. GiftTogether is about sharing the decision.

## Problem & Motivation

Gift shoppers face several challenges:

- **Choice Overload:** Too many products and too much time spent searching for the right gift.
- **Fragmented Knowledge:** Different friends know different aspects of the recipient's personality and interests.
- **Limited Individual Budgets:** A single shopper may not be able to afford the most meaningful gift.
- **Group Coordination:** Reaching an agreement and splitting costs can be time-consuming.

GiftTogether addresses these challenges through a unified, recommendation-driven group gifting experience.

## Key Features

| Feature | Description |
| --- | --- |
| 👥 Group Preference Aggregation | Combine gift ideas and recipient interests from multiple contributors. |
| 💰 Budget Pooling | Allow each contributor to set an individual budget and automatically calculate the total. |
| 🧠 Personalized Recommendations | Generate relevant gift recommendations using a hybrid scoring model. |
| 📈 Trend-Aware Ranking | Incorporate product trend signals into recommendation scores. |
| 🗳️ Collaborative Voting | Allow group members to vote for their favorite gift options. |
| 🧾 Cost Allocation | Calculate individual contributions based on the selected gift and budget constraints. |
| 🛒 Walmart Shopping Integration | Provide product images and direct links to Walmart product pages when available. |

## How It Works

GiftTogether simplifies the group gifting experience into three stages.

### 01 — Plan Together

- Enter the recipient's information and gifting occasion.
- Invite contributors to share their gift ideas and recipient interests.
- Set individual budgets.
- Aggregate preferences and calculate the total group budget.

### 02 — Discover & Vote

- Generate personalized gift recommendations.
- Filter products based on the combined budget.
- Present the top five eligible gift options.
- Allow contributors to vote for their favorite products.

### 03 — Finalize & Split

- Identify the winning gift through collaborative voting.
- Calculate individual cost contributions.
- Display the final gift and remaining budget.
- Direct users to Walmart to complete their purchase.

## Product Showcase

### Plan Together

![Plan Together](docs/images/plan-together.png)

### Discover & Vote

![Discover and Vote](docs/images/discover-and-vote.png)

### Finalize & Split

![Finalize and Split](docs/images/finalize-and-split.png)


## Example Use Case

Imagine three friends shopping for Emily's birthday.

| Contributor | Recipient Interests | Budget |
| --- | --- | ---: |
| Andy | Hiking and camping | $40 |
| Betty | Coffee and cooking | $40 |
| Cindy | Travel and photography | $40 |
| **Total** | **Combined preferences** | **$120** |

Instead of searching independently, the group combines its knowledge and purchasing power.

GiftTogether uses these shared preferences to recommend relevant products within the $120 budget. The contributors then vote for their favorite options and select a gift together.

## System Architecture

```mermaid
flowchart TD
    A[Group Preferences and Individual Budgets] --> B[Group Preference Aggregation]
    B --> C[Hybrid Recommendation Engine]

    D[Walmart Product Data] --> E[Data Cleaning and Feature Engineering]
    F[External Trend Signals] --> E
    E --> C

    C --> G[Budget and Relevance Filtering]
    G --> H[Top 5 Gift Recommendations]
    H --> I[Collaborative Voting]
    I --> J[Final Gift Selection]
    J --> K[Cost Allocation]
    K --> L[Walmart Product Page]

    classDef input fill:#EAF3F9,stroke:#0071CE,color:#00334D
    classDef engine fill:#0071CE,stroke:#0071CE,color:#FFFFFF
    classDef output fill:#FFC220,stroke:#E5AA00,color:#00334D

    class A,D,F input
    class C engine
    class H,J,L output
```

## Recommendation Engine

GiftTogether uses a hybrid recommendation model that combines textual similarity, structured preference matching, and product trend signals.

### 1. Group Preference Aggregation

Individual inputs are aggregated into a unified group profile:

- **Textual preferences:** Combine natural-language gift descriptions.
- **Interest tags:** Merge and deduplicate recipient interests.
- **Occasion:** Incorporate the selected gifting occasion.
- **Budget:** Sum individual budget contributions.

The resulting group profile serves as the input to the recommendation engine.

### 2. Hybrid Product Scoring

Each product is evaluated using four complementary signals.

| Scoring Component | Default Weight | Purpose |
| --- | ---: | --- |
| TF-IDF Cosine Similarity | 45% | Measure textual relevance between gift ideas and product descriptions. |
| Interest Matching | 25% | Match products with recipient interests. |
| Occasion Matching | 15% | Identify products suitable for the gifting occasion. |
| Trend Score | 15% | Incorporate product popularity and trend signals. |

The default hybrid scoring function is:

$$
S(p) = 0.45S_{\text{similarity}}(p)
+ 0.25S_{\text{interest}}(p)
+ 0.15S_{\text{occasion}}(p)
+ 0.15S_{\text{trend}}(p)
$$

### 3. Dynamic Weight Adjustment

When certain preference signals are unavailable, the recommendation engine adjusts and normalizes the active weights.

This allows the system to accommodate both detailed and incomplete user inputs.

### 4. Budget-Constrained Ranking

The total available group budget is calculated as:

$$
B_{\text{group}} = \sum_{i=1}^{n} B_i
$$

Products must satisfy the budget constraint:

$$
\text{Price}(p) \leq B_{\text{group}}
$$

Eligible products are ranked according to their hybrid recommendation scores, and up to five relevant products are returned.

### 5. Collaborative Decision-Making

After receiving the recommended products, contributors vote for their preferred gifts.

The voting mechanism helps the group reach a collective decision rather than relying exclusively on the recommendation model.

Once a gift is selected, the platform calculates individual cost contributions while respecting each contributor's budget.

## Data Collection & Preparation

The recommendation system incorporates Walmart product information and external trend signals.

### Product Information

| Attribute | Description |
| --- | --- |
| Product ID | Unique product identifier |
| Product Name | Product title |
| Brand | Product brand |
| Category | Product category |
| Price | Product price |
| Product Text | Text used for similarity scoring |
| Interest Tags | Relevant recipient interests |
| Occasion Tags | Suitable gifting occasions |
| Trend Score | Normalized product trend signal |
| Product URL | Link to the Walmart product page |
| Image URL | Product image for the user interface |

### Data Processing Pipeline

```mermaid
flowchart LR
    A[Raw Product Data] --> C[Data Cleaning]
    B[Trend Signals] --> C
    C --> D[Feature Engineering]
    D --> E[TF-IDF Vectorization]
    E --> F[Recommendation Engine]
```

The data preparation process transforms raw product information into structured features suitable for personalized recommendation and ranking.

## Scenario Testing

The prototype is designed to support different gifting situations and group sizes.

| Scenario | Contributors | Group Budget | Occasion |
| --- | ---: | ---: | --- |
| Individual Gifting | 1 | $20 | Birthday |
| Small Group Gifting | 3 | $120 | Birthday |
| Large Group Gifting | 8 | $600 | Graduation |

These scenarios illustrate how GiftTogether accommodates different budgets, recipient interests, and contributor counts.

Functional validation focuses on:

- Correct group budget aggregation.
- Product relevance and budget eligibility.
- Unique product recommendations.
- Collaborative voting and final gift selection.
- Individual cost allocation.

## Technology Stack

| Layer | Technology |
| --- | --- |
| Frontend | Streamlit |
| Backend | Python |
| Data Processing | Pandas, NumPy |
| Text Representation | TF-IDF |
| Similarity Measurement | Cosine Similarity |
| Machine Learning | Scikit-learn |
| Recommendation Strategy | Hybrid Scoring and Dynamic Weight Adjustment |
| Group Decision | Preference Aggregation and Collaborative Voting |
| Product Data | Walmart Product Information and Trend Signals |

## Getting Started

### Prerequisites

- Python
- pip
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/hanshenghuang/gift-together.git
cd gift-together
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment.

**Windows (PowerShell)**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements-live.txt
```

### 4. Launch the Application

**Windows (PowerShell)**

```powershell
$env:GIFT_BACKEND="live"
streamlit run app.py
```

**macOS / Linux**

```bash
GIFT_BACKEND=live streamlit run app.py
```

Open the application in your browser:

http://localhost:8501

<!--
## Live Demo

Experience GiftTogether:

[Launch GiftTogether](YOUR_DEMO_URL)
-->

## Business Impact

GiftTogether creates potential value for both customers and Walmart.

| Customer Value | Potential Business Value |
| --- | --- |
| More personalized gift discovery | Improved product discovery and conversion |
| Greater purchasing power through budget pooling | Potential increase in average order value |
| Collaborative shopping experience | Increased customer engagement |
| Reduced decision-making friction | Reduced purchase abandonment |
| Direct access to Walmart products | Additional purchase opportunities |

For example, eight contributors with individual budgets of $75 can collectively access gifts priced up to $600.

This represents an eightfold increase in available purchasing power compared with one contributor's budget.

These benefits represent potential business opportunities rather than measured commercial outcomes.

## Current Scope

GiftTogether is a functional proof of concept developed for the Walmart Case Competition.

The current prototype focuses on recommendation, collaborative decision-making, and cost allocation. Multi-user synchronization, live inventory integration, and payment processing are opportunities for future development.

## Acknowledgments

Special thanks to Walmart, UC Berkeley, and the organizers of the 2026 Walmart Case Competition for providing the opportunity to explore innovative solutions for the future of gifting.

This project is an independent student competition prototype and is not an official Walmart product.

---

<div align="center">

### 🎁 GiftTogether

**Different ideas. One meaningful gift.**

Built with collaboration, data, and creativity.

</div>
