
# **AI Fitness Assistant**

A **Streamlit-based fitness companion** that combines workout tracking, AI-powered coaching, and document-based knowledge retrieval using Retrieval-Augmented Generation (RAG).

---

## **🚀 Features**

### **🔐 User Authentication**

* Account creation and login system
* Session management using Streamlit
* JSON-based credential storage

### **📋 Workout Planner**

* AI-generated personalized workout plans
* Inputs: goals, days per week, mood, injuries
* Fallback plan if AI fails

### **📝 Workout Logger**

* Track workouts with:

  * Duration, calories, intensity
  * Sets, reps, distance
  * Mood and notes
* Filter and view workout history

### **📊 Progress Dashboard**

* Workout streak tracking
* Calorie progress monitoring
* Weight tracking charts
* AI-generated motivation

### **🤖 AI Coach**

* Modes:

  * Workout 🏋️
  * Diet 🥗
  * Both 💪🥗
* Context-aware responses using workout history

### **📄 Chat with PDF (RAG)**

* Upload PDF/TXT files
* Ask questions based on document content
* Uses Chroma vector database for semantic search

### **⚖️ BMI Calculator**

* Calculates BMI
* Categorizes:

  * Underweight
  * Normal
  * Overweight
  * Obese
* Provides health recommendations

---

## **🏗️ Project Structure**

```
AI_Fitness_Assistant/
│
├── app.py
├── modules/
│   ├── ui/
│   ├── services/
│   ├── agents/
│   ├── rag/
│   └── core/
│
├── database/
│   ├── data/
│   └── db.py
│
├── chroma_db/
├── rag_data/
├── requirements.txt
└── .env
```

---

## **⚙️ Tech Stack**

* **Frontend/UI:** Streamlit
* **Backend Logic:** Python
* **AI Integration:** LLM via EURIAI API
* **Database:** JSON (local storage)
* **Vector Store:** ChromaDB
* **RAG:** Custom retrieval + LLM prompting

---

## **📦 Installation**

### **1. Clone the Repository**

```bash
git clone https://github.com/Ayankhan79/AI-Fit-Unlox.git
cd AI_Fitness_Assistant
```

### **2. Create Virtual Environment**

```bash
python -m venv .venv
.\.venv\Scripts\activate   # Windows
```

### **3. Install Dependencies**

```bash
pip install -r requirements.txt
```

---

## **🔑 Environment Setup**

Create a `.env` file in the root directory:

```
EURIAI_API_KEY=your_api_key_here
```

---

## **▶️ Running the App**

```bash
streamlit run app.py
```

Then open the URL shown in your browser.

---

## **🧠 How It Works**

1. User logs in or creates an account
2. Navigates via sidebar:

   * Dashboard
   * Planner
   * Logger
   * Coach
   * Chat with PDF
   * BMI Calculator
3. Data is stored locally in JSON files
4. AI enhances:

   * Workout planning
   * Coaching responses
   * Document-based Q&A

---

## **💾 Data Storage**

* **JSON Files:**

  * users.json
  * planner.json
  * progress.json
  * weight.json

* **ChromaDB:**

  * Stores embeddings for document search

---

## **🧩 Modules Overview**

* **UI (`modules/ui/`)** → Streamlit screens
* **Services (`modules/services/`)** → Business logic
* **Agents (`modules/agents/`)** → AI prompt handling
* **RAG (`modules/rag/`)** → Document ingestion & retrieval
* **Core (`modules/core/`)** → Shared utilities

---

## **📌 Key Notes**

* Uses `TOKENIZERS_PARALLELISM=false` for smoother runtime
* Supports **PDF and TXT uploads**
* Built for **local development and prototyping**

---

## **⚠️ Limitations**

* No production-grade authentication (no encryption)
* AI responses depend on external model quality
* RAG accuracy depends on retrieved content
* Not optimized for large-scale deployment

---

## **🔧 Extending the Project**

* Add new AI prompts in `modules/agents/`
* Create new UI screens in `modules/ui/`
* Extend storage via `database/` repositories

---
