# PhishShield: Real-Time Malicious Link & Cyber Fraud Detection System

[![Java](https://img.shields.io/badge/Java-SE%2021-ED8B00?logo=openjdk&logoColor=white)](https://adoptium.net/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Machine Learning](https://img.shields.io/badge/Model-Logistic%20Regression%20Sigmoid-0D6EFD)](https://en.wikipedia.org/wiki/Logistic_regression)
[![Accuracy](https://img.shields.io/badge/Accuracy-98.0%25-28A745)]()
[![Precision](https://img.shields.io/badge/Precision-100.0%25-28A745)]()
[![VTU Course](https://img.shields.io/badge/VTU-1BCP308%20(Community%20Project)-7952B3)]()

> **Visvesvaraya Technological University (VTU) — 3rd Semester AIML / CSE-AIML**  
> **Course Code**: `1BCP308: Community Project / Societal Project (Project-Based Learning)`  
> **Target SDGs**: UN SDG 9 (Industry, Innovation & Infrastructure) & SDG 16 (Peace, Justice & Strong Institutions)

---

## 📌 1. Project Overview & Societal Problem Statement

In India and developing digital economies, everyday computer users, senior citizens, and students are relentlessly targeted by coercive social engineering frauds through WhatsApp Web, SMS, and Email:
1. **"Digital Arrest" Extortion**: Scammers posing as CBI, Mumbai Police, or Supreme Court officers threatening fabricated warrants via malicious links.
2. **Utility Power-Cut Scams**: Threatening immediate electricity disconnection at 9:30 PM due to unpaid electricity bills (BESCOM / State Discoms).
3. **Banking & KYC Suspension**: Threatening bank account deactivation within 24 hours to phish PAN/Aadhaar credentials.
4. **Part-Time Telegram Task Scams**: Fake ₹5,000 daily work-from-home offers masquerading as Amazon/Flipkart recruiters.

### The Solution: PhishShield
Rather than relying on passive websites or heavy cloud servers, **PhishShield** is an autonomous **native desktop cybersecurity assistant**. It intercepts copied text from the **Windows OS clipboard in real-time** via an OS background daemon thread, extracts an **11-dimensional feature vector**, and runs client-side statistical inference using a trained **Logistic Regression Sigmoid Classifier** in **under 8 milliseconds**.

---

## 🏗️ 2. System Architecture

```mermaid
flowchart TD
    subgraph "1. Input & OS Integration Layer"
        User["User pastes text / URL"] --> Input["PhishShieldApp (JFrame)"]
        Clip["Windows OS System Clipboard"] -->|Polls every 1.5s| Daemon["OS Daemon Thread (setDaemon)"]
        Daemon -->|SwingUtilities.invokeLater| Input
    end

    subgraph "2. Feature Engineering Pipeline (R^11)"
        Input --> Tokenizer["Regex Hostname Tokenizer"]
        Tokenizer --> FExt["FeatureExtractor Engine"]
        Trie["ScamKeywordTrie (Prefix Tree)"] -->|O(L) Pattern Search| FExt
        FExt --> Norm["Min-Max Normalization [0.0, 1.0]"]
    end

    subgraph "3. Statistical Inference Layer"
        Norm --> LR["Logistic Regression Classifier"]
        LR --> Logit["Linear Logit: z = w0 + Σ wi*xi"]
        Logit --> Sigmoid["Sigmoid Activation: σ(z) = 1 / (1 + e^-z)"]
        Sigmoid --> Prob["P(Phishing | x) in [0.0, 1.0]"]
    end

    subgraph "4. Diagnostic Output Layer"
        Prob --> Dec{"Decision Boundary"}
        Dec -->|P >= 0.60| Red["🚨 HIGH RISK PHISHING (Red)"]
        Dec -->|0.30 <= P < 0.60| Orange["⚠️ MODERATE CAUTION (Orange)"]
        Dec -->|P < 0.30| Green["✅ SAFE / BENIGN (Green)"]
        Dec --> XAI["Transparent Feature Attribution Breakdown"]
    end
```

---

## 🔬 3. Machine Learning Methodology

### 3.1 Supervised Binary Classification Task
* **Input Space ($\mathcal{X}$)**: Message strings and URL candidates $s \in \mathcal{S}$.
* **Feature Mapping ($\phi$)**: Maps $s \mapsto \mathbf{x} \in \mathbb{R}^{11}$, where each $x_i \in [0.0, 1.0]$.
* **Target Space ($\mathcal{Y}$)**: $y \in \{0, 1\}$, where $0 = \text{Benign}$ and $1 = \text{Phishing}$.
* **Hypothesis**: $h_{\mathbf{w}, b}(\mathbf{x}) = \sigma(\mathbf{w}^T \mathbf{x} + b) = P(Y = 1 \mid \mathbf{x})$.

### 3.2 The 11 Extracted Features

| Feature | Name | Extraction Formula & Domain Meaning | Learned Weight ($w_i$) |
| :---: | :--- | :--- | :---: |
| **$x_1$** | **URL Length** | $\min(1.0, \text{len} / 85.0)$ — Phishing URLs hide payloads in deep paths. | **$+1.60$** |
| **$x_2$** | **Host Dot Count** | $\min(1.0, \max(0, \text{dots}-1) / 3.0)$ — Quantifies nested subdomains. | **$+1.20$** |
| **$x_3$** | **Hyphen Count** | $\min(1.0, \text{hyphens} / 3.0)$ — Brand spoofing indicator (`bescom-bill-pay`). | **$+2.20$** |
| **$x_4$** | **Raw IP Address** | Binary $\{0, 1\}$ — Direct IP hosting (`http://192.168.1.1`) indicates evasion. | **$+3.50$** |
| **$x_5$** | **Link Shortener** | Binary $\{0, 1\}$ — Identifies `bit.ly`, `tinyurl`, `cutt.ly` masking targets. | **$+2.90$** |
| **$x_6$** | **Suspicious TLD** | Binary $\{0, 1\}$ — Flags high-risk cheap extensions (`.xyz`, `.top`, `.icu`). | **$+3.75$** |
| **$x_7$** | **Subdomain Depth** | $\min(1.0, \max(0, \text{levels}-2) / 3.0)$ — Measures domain layering depth. | **$+1.50$** |
| **$x_8$** | **Digit Ratio** | $\min(1.0, (\text{digits} / (\text{letters} + 1)) \times 2.0)$ — Entropy indicator. | **$+1.60$** |
| **$x_9$** | **Urgency Index** | $\min(1.0, \text{hits} / 2.0)$ — Extortion phrases from Trie (*disconnected*, *blocked*). | **$+3.35$** |
| **$x_{10}$** | **Impersonation Index**| $\min(1.0, \text{hits} / 3.0)$ — Authority tokens from Trie (*cbi*, *police*, *kyc*). | **$+3.55$** |
| **$x_{11}$** | **Institutional Credential**| Binary $\{0, 1\}$ — Authenticated `.gov.in`, `.nic.in`, `.ac.in` domains. | **$\mathbf{-9.50}$** |

### 3.3 Mathematical Equations
$$\text{Linear Logit: } z = w_0 + \sum_{i=1}^{11} w_i x_i \quad \text{where prior baseline } w_0 = -3.85$$

$$\text{Sigmoid Activation: } P(\text{Phishing} \mid \mathbf{x}) = \sigma(z) = \frac{1}{1 + e^{-z}}$$

$$\text{Loss Function: } \mathcal{L}(\mathbf{w}, b) = -\frac{1}{M} \sum_{k=1}^M \left[ y_k \ln(p_k) + (1 - y_k) \ln(1 - p_k) \right]$$

### 3.4 Optimization & Training
Trained in Python (`train_phish_model.py`) using Batch Gradient Descent ($\alpha = 0.3, \text{epochs} = 400$) on a balanced empirical benchmark corpus of 50 samples representing live Indian cyber threats and authenticated portals.

---

## 📊 4. Empirical Evaluation & Confusion Matrix

```
                    PREDICTED MALICIOUS   PREDICTED BENIGN
ACTUAL PHISHING       TP = 24                FN = 1
ACTUAL LEGITIMATE     FP = 0                 TN = 25
```

* **Accuracy**: **98.0%**
* **Precision**: **100.0%** (Zero false alarms on legitimate banking and government portals)
* **Recall (Sensitivity)**: **96.0%** (Intercepts 24 out of 25 live attacks)
* **F1-Score**: **97.9%**
* **Inference Latency**: **$< 8\text{ ms}$** (pure Java memory arithmetic)

---

## 🛠️ 5. Edge-Case Generalization & Engineering Bug Fixes

### Case 1: Substring Collision on `joinsuperset.com`
* **Issue**: The campus placement portal `https://app.joinsuperset.com/launchpad` scored an unexpected 25% penalty.
* **Root Cause**: A naive `contains("t.co")` matched inside `joinsuperse-`**`t.co`**`-m`.
* **Fix**: Implemented strict Regex Domain Boundary Tokenization so hostnames must equal or end in `.t.co`. Corrected score to **15% (Safe Green)**.

### Case 2: Government Portal False Positive on `vahan.parivahan.gov.in`
* **Issue**: Official Parivahan portal scored **66% High Risk**.
* **Root Cause**: 77-character length, 4 dots, and 2 subdomains accumulated positive structural logit $z = +0.67 \rightarrow \sigma(0.67) = 66\%$.
* **Fix**: Added **Feature $x_{11}$ (Institutional Domain Credential)** with a strong negative bias ($w_{11} = -9.50$) for cryptographically secured `.gov.in` and `.nic.in` registries. Drives logit $z = -8.83 \rightarrow P = 0.0001$ (**0% Safe Green**).

---

## 🎓 6. Academic Curriculum Alignment (VTU 3rd Sem)

| Subject Area | Syllabus Concept | Real Implementation in PhishShield |
| :--- | :--- | :--- |
| **Operating Systems (OS)** | **Daemon Threads & Concurrency** | Background thread (`setDaemon(true)`) monitors Windows system clipboard without freezing GUI. |
| **Operating Systems (OS)** | **Process Synchronization** | Swing Event Dispatch Thread (EDT) safe queuing via `SwingUtilities.invokeLater()`. |
| **Data Structures (DS)** | **Trie (Prefix Tree)** | Implements multi-way Trie for simultaneous $O(L)$ multi-keyword extraction across long text. |
| **Data Structures (DS)** | **Hash Sets** | Constant-time $O(1)$ lookup for high-risk TLDs and URL shortener hosts. |
| **OOP with Java** | **Modular Architecture** | Clean separation of concerns: `FeatureExtractor`, `LogisticRegressionClassifier`, `ScamKeywordTrie`, `PhishShieldApp`. |

---

## 🚀 7. Quick Start & Execution

### Prerequisites
* **Java Development Kit (JDK 11 or higher, recommended Java 21)**: [Download OpenJDK](https://adoptium.net/)
* **Python 3.8+** (Optional, only needed to re-train the model or compile presentations): `pip install -r requirements.txt`

### 1-Click Execution (Windows)
* **Run Desktop Application**: Double-click `Run-PhishShield.bat`
* **Re-train ML Model**: Double-click `Train-ML-Model.bat`
* **Generate 9-Slide ML Presentation**: Double-click `Generate-ML-PPT.bat`
* **Generate Teammate PDF Guide**: Double-click `Generate-Update-PDF.bat`
* **Push to GitHub**: Double-click `Push-To-GitHub.bat`

### Manual CLI Execution
```bash
# 1. Compile and Run Java Desktop Application
javac -d bin PhishShieldApp.java
java -cp bin PhishShieldApp

# 2. Run Python ML Supervised Training Pipeline
python train_phish_model.py

# 3. Generate ML Presentation PowerPoint Deck
python make_ml_ppt.py
```

---

## 📂 8. Repository Structure

```
PhishShield/
├── PhishShieldApp.java            # Main Java SE 21 Desktop GUI & Embedded ML Inference
├── train_phish_model.py           # Python Logistic Regression Supervised Training
├── make_ml_ppt.py                 # PowerPoint (python-pptx) 9-Slide Deck Generator
├── generate_latest_update_pdf.py  # 3-Page Teammate ML Guide PDF Generator
├── quick_test_samples.txt         # 13 Curated Threat and Benign Test URLs
├── requirements.txt               # Python package dependencies
├── .gitignore                     # Git ignore rules for Java/Python/OS files
├── README.md                      # Comprehensive academic documentation
├── Run-PhishShield.bat            # 1-Click Desktop App Launcher
├── Train-ML-Model.bat             # 1-Click Python Model Training Launcher
├── Generate-ML-PPT.bat            # 1-Click PowerPoint Deck Generator
├── Generate-Update-PDF.bat        # 1-Click Teammate PDF Guide Generator
└── Push-To-GitHub.bat             # 1-Click Private GitHub Repository Uploader
```

---

## 👥 9. Authors & Academic Credits
* **Course**: `1BCP308: Community Project / Societal Project (Project-Based Learning)`
* **Institution**: Visvesvaraya Technological University (VTU)
* **Department**: Department of Artificial Intelligence & Machine Learning (AIML)
* **Academic Year**: 2026–2027
