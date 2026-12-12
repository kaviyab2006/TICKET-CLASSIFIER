TicketSense AI



A support-ticket classifier. Paste a customer message and the app predicts which team should handle it and how urgent it is.

AI/ML Capstone, Project 01 (Easy track): Support-Ticket Category Classifier.

Table of Contents

Features
Tech Stack
Getting Started
Usage
Model and Results
Project Structure
Optional Settings
Troubleshooting
Data

Features
Category prediction: Billing & Payments, Account Access, Orders & Delivery, General & Feedback
Urgency label: Low, Medium or High from keyword rules (for example "urgent", "not working")
Detail extraction: order IDs and product names found in the ticket text
Human review flag: tickets the model is less than 50% sure about are marked "Needs human review"
Web app: welcome page, sign up and login, ticket sorting and a session history
Tech Stack
Layer	    Tools
Data and ML	Python, pandas, scikit-learn
Classifier	TF-IDF + Logistic Regression (compared with Naive Bayes)
Urgency	Keyword rules
Extraction	spaCy (rule-based matcher) and regular expressions
App	Streamlit

Getting Started

Prerequisites
Python 3.12 (python.org; on Windows tick "Add python.exe to PATH")
Internet access for the first setup (libraries and dataset are downloaded)

Installation
bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>

Create and activate a virtual environment:

Windows (Command Prompt)	Mac / Linux
py -3.12 -m venv .venv	python3.12 -m venv .venv
.venv\Scripts\activate	source .venv/bin/activate

Install the libraries and train the model:

bash
python -m pip install -r requirements.txt
python train.py

train.py downloads the dataset, compares two models, prints the scores and saves the best model.

Run the app
bash
python -m streamlit run app.py

Open http://localhost:8501. Press Ctrl + C to stop.

Run the tests
bash
python -m tests.test_project

Usage
Click Get started and create an account (password of 8 or more characters).
Log in. You land on Sort a ticket.
Type a ticket, or pick an example in the sidebar, then click Sort ticket.
Open History to see the tickets sorted in this session. Click Log out when done.
Model and Results

Text is cleaned, converted to TF-IDF features (words and word pairs) and classified with Logistic Regression, chosen over Naive Bayes by 5-fold cross-validation.

Evaluation	Accuracy	Macro F1
Test set (4,717 tickets)	0.997	0.998
24 new hand-written tickets	0.875	0.870

The dataset is generated from patterns, so the test-set score is optimistic; the hand-written tickets are the more realistic measure. The data has no technical-issue category, so the model cannot predict one. Full numbers are written to reports/ when you run train.py, and the method is explained in WRITEUP.md.

Project Structure
text
.
├── app.py                  # Streamlit app: welcome, login, sorting, history
├── train.py                # Download data, compare models, evaluate, save
├── requirements.txt
├── WRITEUP.md              # Short project write-up
├── src/
│   ├── preprocess.py       # Text cleaning
│   ├── urgency.py          # Keyword urgency rules
│   ├── extract.py          # Order ID and product extraction
│   └── predict.py          # Combines model, urgency and extraction
├── tests/
│   ├── test_project.py     # Unit tests
│   └── challenge_tickets.csv   # 24 extra test tickets
├── models/model.pkl        # Saved model (created by train.py)
└── reports/                # Metrics and classification report

users.db is created locally when someone signs up and is not stored in Git.

Optional Settings

Own dataset: python train.py --data my.csv --text-col "Ticket Description" --label-col "Ticket Type" (replaces the saved model).
Front-page photo: save a picture as background.jpg next to app.py.
Troubleshooting
Problem	Fix

ModuleNotFoundError: No module named 'spacy' (or another library)	The virtual environment is not active or the install did not finish. Activate it, then run python -m pip install -r requirements.txt.
"No model found" in the app	Run python train.py, then refresh the page.
PowerShell blocks the activate command	Use Command Prompt instead.
Library install fails	Check python --version. If it is not 3.12, install 3.12, delete .venv and repeat the setup.
Port 8501 is in use	Add --server.port 8502 to the run command.

Data

Bitext customer support dataset. See that page for its licence terms.