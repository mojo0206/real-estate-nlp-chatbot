# Real Estate NLP Chatbot

## 1. Project Overview

The Real Estate NLP Chatbot is a document-based chatbot developed using Natural Language Processing (NLP). It is designed to answer user queries related to real-estate websites by retrieving relevant information from PDF user manuals.

The current implementation uses sample test manuals for Magicbricks, Housing.com and 99acres.

## 2. Objectives

- Develop an NLP-based chatbot for real-estate website queries.
- Extract and process information from PDF user manuals.
- Identify relevant information based on user questions.
- Support both keyword-based and semantic search.
- Provide relevant responses using retrieved document content.
- Handle unrelated questions with appropriate responses.

## 3. Technologies Used

| Technology / Package | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | Web application framework |
| spaCy | Text preprocessing and lemmatization |
| Sentence Transformers | Semantic search using MiniLM |
| Scikit-learn | TF-IDF vectorization and cosine similarity |
| PyMuPDF | Extracting text from PDF documents |
| Jinja2 | Rendering HTML templates |
| HTML, CSS, JavaScript | Chatbot frontend |

## 4. NLP Methodology

The chatbot follows a document-based information retrieval approach.

1. **Document Extraction:** PyMuPDF extracts text from PDF user manuals.
2. **Text Cleaning:** Unnecessary spaces, metadata and irrelevant sections are removed.
3. **Text Chunking:** Extracted content is divided into smaller sections.
4. **Text Preprocessing:** spaCy performs tokenization, lemmatization and stop-word removal.
5. **TF-IDF:** Converts text into numerical representations for keyword-based matching.
6. **Semantic Embeddings:** MiniLM generates sentence embeddings to identify semantically similar questions.
7. **Similarity Calculation:** Cosine similarity measures the similarity between user queries and document chunks.
8. **Hybrid Ranking:** Semantic and TF-IDF scores are combined to rank relevant results.
9. **Response Generation:** The highest-ranked relevant document chunk is returned as the chatbot's response.

## 5. Project Structure

```text
General_NLP_Chatbot/
├── documents/
│   ├── 99acres_NLP_Test_Manual.pdf
│   ├── Housing_com_NLP_Test_Manual.pdf
│   └── Magicbricks_NLP_Test_Manual.pdf
├── static/
│   ├── script.js
│   └── style.css
├── templates/
│   └── index.html
├── app.py
├── document_reader.py
├── text_processor.py
├── search_engine.py
├── response_generator.py
├── requirements.txt
├── README.md
└── .gitignore
```

## 6. Installation and Setup

### Prerequisites

- Python 3.10 or later
- Git
- Internet connection for downloading dependencies and the MiniLM model

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd General_NLP_Chatbot
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 3: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Download the spaCy Language Model

```bash
python -m spacy download en_core_web_sm
```

### Step 6: Run the Application

```bash
uvicorn app:app --reload
```

Open the application in your browser:

http://127.0.0.1:8000

## 7. Sample User Queries

- How do I post a property on Magicbricks?
- Can I upload photos to my property listing?
- How can I edit my property details?
- How do I check my package validity?

## 8. Response Handling

The chatbot handles three types of situations:

- **Relevant query:** Retrieves the best matching information from the available manuals.
- **Information not found:** Informs the user when a related answer is unavailable in the documents.
- **Out-of-domain query:** Politely informs the user that the chatbot is designed for real-estate website-related queries.

## 9. Documents Used

The `documents/` directory contains three sample test manuals:

- 99acres NLP Test Manual
- Housing.com NLP Test Manual
- Magicbricks NLP Test Manual

These documents are compiled test resources based on publicly accessible help-centre information. They are not official or complete reproductions of the respective websites' manuals.

## 10. Project Limitations

- Responses are limited to the information available in the uploaded PDF documents.
- The chatbot does not generate new information using a generative language model.
- Answer quality depends on document content, text extraction and similarity thresholds.
- The current implementation is designed for real-estate website-related queries.

## 11. Future Enhancements

- Support additional real-estate website manuals.
- Improve document retrieval and answer relevance.
- Add support for more document formats.
- Improve handling of ambiguous user queries.

## 12. User Manual

Refer to the separate `user_manual/` directory for instructions on using the chatbot.
