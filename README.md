# TicketSense AI

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E?logo=scikitlearn&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)
![spaCy](https://img.shields.io/badge/spaCy-NLP-09A3D5?logo=spacy&logoColor=white)

**A support-ticket classifier.** Paste a customer message and the app predicts which team should handle it and how urgent it is.

> AI/ML Capstone, Project 01 (Easy track): Support-Ticket Category Classifier

---

## Table of Contents

1. [Features](#features)
2. [Tech Stack](#tech-stack)
3. [Getting Started](#getting-started)
4. [Usage](#usage)
5. [Model and Results](#model-and-results)
6. [Project Structure](#project-structure)
7. [Optional Settings](#optional-settings)
8. [Troubleshooting](#troubleshooting)
9. [Data](#data)

---

## Features

- **Category prediction:** Billing & Payments, Account Access, Orders & Delivery, General & Feedback
- **Urgency label:** Low, Medium or High, from keyword rules (for example "urgent", "not working")
- **Detail extraction:** order IDs and product names found in the ticket text
- **Human review flag:** tickets the model is less than 50% sure about are marked "Needs human review"
- **Web app:** welcome page, sign up and login, ticket sorting and a session history

---

## Tech Stack

| Layer | Tools |
|---|---|
| Data and ML | Python, pandas, scikit-learn |
| Classifier | TF-IDF + Logistic Regression (compared with Naive Bayes) |
| Urgency | Keyword rules |
| Extraction | spaCy (rule-based matcher) and regular expressions |
| App | Streamlit |

---

## Getting Started

### Prerequisites

- Python 3.12 from [python.org](https://www.python.org/downloads/) (on Windows, tick "Add python.exe to PATH")
- Internet access for the first setup (libraries and dataset are downloaded)

### Step 1: Get the code

```bash
git clone https://github.com/kaviyab2006/TICKET-CLASSIFIER.git
cd TICKET-CLASSIFIER
```

### Step 2: Create a virtual environment

**Windows (Command Prompt):**

```bash
py -3.12 -m venv .venv
.venv\Scripts\activate
```

**Mac / Linux:**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

You should now see `(.venv)` at the start of the line.

### Step 3: Install the libraries

```bash
python -m pip install -r requirements.txt
```

### Step 4: Train the model

```bash
python train.py
```

This downloads the dataset, compares two models, prints the scores and saves the best model.

### Step 5: Run the app

```bash
python -m streamlit run app.py
```

Open http://localhost:8501 in your browser. Press `Ctrl + C` in the terminal to stop.

### Run the tests (optional)

```bash
python -m tests.test_project
```

---

## Usage

1. Click **Get started** and create an account (password of 8 or more characters).
2. Log in. You land on **Sort a ticket**.
3. Type a ticket, or pick an example in the sidebar, then click **Sort ticket**.
4. Open **History** to see the tickets sorted in this session.
5. Click **Log out** when done.

---

## Model and Results

Text is cleaned, converted to TF-IDF features (words and word pairs) and classified with Logistic Regression, which was chosen over Naive Bayes by 5-fold cross-validation.

| Evaluation | Accuracy | Macro F1 |
|---|---|---|
| Test set (4,717 tickets) | 0.997 | 0.998 |
| 24 new hand-written tickets | 0.875 | 0.870 |

**Please note:**

- The dataset is generated from patterns, so the test-set score is optimistic. The hand-written tickets are the more realistic measure.
- The data has no technical-issue category, so the model cannot predict one.

Full numbers are written to `reports/` when you run `train.py`. The method is explained in [WRITEUP.md](WRITEUP.md).

---

## Project Structure

```text
.
├── app.py                      # Streamlit app: welcome, login, sorting, history
├── train.py                    # Download data, compare models, evaluate, save
├── requirements.txt
├── WRITEUP.md                  # Short project write-up
├── src/
│   ├── preprocess.py           # Text cleaning
│   ├── urgency.py              # Keyword urgency rules
│   ├── extract.py              # Order ID and product extraction
│   └── predict.py              # Combines model, urgency and extraction
├── tests/
│   ├── test_project.py         # Unit tests
│   └── challenge_tickets.csv   # 24 extra test tickets
├── models/
│   └── model.pkl               # Saved model (created by train.py)
└── reports/                    # Metrics and classification report
```

`users.db` is created locally when someone signs up and is not stored in Git.

---

## Optional Settings

- **Use your own dataset** (this replaces the saved model):

  ```bash
  python train.py --data my.csv --text-col "Ticket Description" --label-col "Ticket Type"
  ```

- **Front-page photo:** save a picture as `background.jpg` next to `app.py`.

---

## Troubleshooting

**`ModuleNotFoundError: No module named 'spacy'` (or another library)**
The virtual environment is not active, or the install did not finish. Activate it, then run `python -m pip install -r requirements.txt`.

**"No model found" in the app**
Run `python train.py`, then refresh the page.

**PowerShell blocks the activate command**
Use Command Prompt instead.

**Library install fails**
Check `python --version`. If it is not 3.12, install 3.12, delete the `.venv` folder and repeat the setup.

**Port 8501 is in use**
Add `--server.port 8502` to the run command.

---

## Data

[Bitext customer support dataset](https://github.com/bitext/customer-support-llm-chatbot-training-dataset). See that page for its licence terms.
