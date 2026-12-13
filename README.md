# 📊 InsightData (AI Analyst Agent)

![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?logo=langchain&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Gemini%203.5%20Flash-8E75B2?logo=google&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458?logo=pandas&logoColor=white)
![Status](https://img.shields.io/badge/Status-Active-success)
[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://insight-data-ai-analyst.streamlit.app/)

## 📌 Overview
**InsightData** is an AI Data Analyst powered by **Google's Gemini 3.5 Flash** and built on the **ReAct (Reasoning + Acting)** architecture with LangChain's Pandas DataFrame agent.

The user loads a dataset, either **CSV/Excel files**, a public **Google Sheets link**, or a **direct CSV link**, and then asks questions in plain language. The agent works like a junior data scientist. It looks at the structure of the data, writes **Python code** (Pandas and Matplotlib), runs that code, reads the result, and writes an answer with a short insight. It can also draw charts, and every chart comes with a download button. The answer is written in the language selected in the sidebar, English or Indonesian, whatever the language of the question.

The agent follows a **Deep Dive** rule. When the user asks *"Why?"*, the prompt tells it not to rely on general assumptions, but to write code that checks other columns (for example price, rating, or discount) and to support the explanation with numbers.

Pandas is a Python library for working with tables of data. An agent is a language model that can use tools. Here the tool is a Python interpreter that already has the loaded tables in it, and the model decides what code to run at each step until it can write the final answer.

> 🔗 **Try it live:** [InsightData on Streamlit Cloud](https://insight-data-ai-analyst.streamlit.app/). You will need your own Google Gemini API key.

### ✨ At a Glance
* 💬 **Ask in plain language.** Type a question about your data in everyday words, for example "What is the average rating per style?". The agent turns it into Pandas code, runs the code on your loaded data, and writes the result back as a normal sentence, so no programming knowledge is needed.
* 📂 **Many data sources.** You can upload one or several `.csv` and `.xlsx` files, paste a public Google Sheets link, or paste a direct link to a `.csv` file. Each uploaded file becomes its own table that the agent can work with, and a link is read as one table.
* 📈 **Charts on request.** Ask for a plot in plain words, for example "Show the top 5 styles as a bar chart". The chart appears directly in the chat, and a **📥 Download Plot** button under it saves the chart as a PNG image, so it can go straight into a report.
* 🧬 **Remembers the conversation.** A buffer memory keeps the whole conversation and gives it to the agent with every new question, so you can ask follow-ups such as "Now only for the top 3" without repeating yourself. The memory can be wiped with the Clear Conversation button.
* 🌐 **Choose the answer language.** Pick English or Indonesian in the sidebar. A rule in the prompt makes the agent answer in the chosen language even when the question is written in the other one, and the language can be changed at any time without loading the data again.
* 🔎 **Deep Dive analysis.** When you ask "Why?", the agent is told to check the data and not to guess. It looks at other columns, such as price or rating, and compares averages and counts, so the explanation is backed by numbers from your own data.
* 🧹 **Automatic cleaning.** When data is loaded, the app removes rows and columns that are completely empty, and rows that are exact duplicates of another row. A pop-up message tells you how many were removed, which prevents many errors that messy files cause.

---

## ✨ Key Features

### 🧠 Pandas ReAct Agent
The agent is created with `create_pandas_dataframe_agent` from `langchain-experimental`. ReAct is a text-based loop in which the model writes its reasoning and its next action as text, the app runs the action, and the result is given back to the model:
1.  **Thought:** The model reads the question and plans the analysis in words, for example which columns it needs and which calculation to run.
2.  **Action:** The model writes Python code for its only tool, `python_repl_ast`, which runs the code with the loaded DataFrames in reach (`df1`, `df2`, and so on).
3.  **Observation:** The result of the code (numbers, tables, or a plot) goes back to the model, which reads it to decide whether it has enough information or needs another step.
4.  **Final Answer:** When the model has enough information, it writes the answer in the selected language, with a short insight and not only the raw numbers.

LangChain's `AgentExecutor` stops an agent after 15 steps for one question. Each loaded dataset is available to the code under a fixed name: `df1` for the first one, then `df2`, `df3`, and so on.

### 📝 The Prompt Rules
The app builds a custom prompt in front of LangChain's standard Pandas agent instructions. Besides the rules, LangChain adds the tool list, the ReAct format, and the result of `print(df.head())` for each DataFrame (the first 5 rows). The custom prompt sets these rules:
* **Data structure:** The first dataset is `df1`, the others are `df2`, `df3`, and so on. If a question needs data from several files, the agent must merge, join, or concatenate them first.
* **Language enforcement:** Respond only in the selected language, translate thoughts and answers into it, and understand questions in other languages. The prompt gives an example: a question in Indonesian must be answered in English while English is selected. The tone must be professional and natural, in cohesive paragraphs and not rigid numbered lists.
* **Parsing error prevention:**
    * For data questions and charts, the agent must use the `python_repl_ast` tool, and right after an `Observation:` it must start with `Final Answer:` and not write another `Thought:`.
    * The raw Python code must never be pasted into the final answer. For charts, the agent only creates the plot object and says that it has visualized the data.
    * For general conversation, such as a greeting, the agent skips the tool and goes straight to the final answer.
* **Smart context:** Create a new Matplotlib plot whenever the user asks for one or changes a previous one, and always add a brief insight to the answer.
* **Deep Dive logic:** For "Why?", "Reason?", or "Explain the trend?", investigate correlations with other columns in code and compare averages or counts, instead of using general assumptions.
* **Memory:** The conversation so far is inserted into the prompt as the chat history, so the agent can see what was asked and answered before. This is what makes follow-up questions possible.

The model is `gemini-3.5-flash` with a temperature of `0.3`. Temperature controls how much randomness the model uses when it writes, and a low value keeps the generated code and answers consistent.

### 🧬 Conversation Memory
* **Buffer memory:** The agent uses LangChain's `ConversationBufferMemory`. It keeps the whole conversation in order, not a summary, and gives it to the agent with every new question. Follow-up questions such as *"Now only for the top 3"* can therefore refer to earlier answers.
* **Cost of memory:** Because the full conversation is sent each time, long conversations use more tokens and more API quota.
* **Lives in the session:** The memory is kept in Streamlit session state. It lasts as long as the browser tab, it is lost on refresh, and it is separate for each visitor.
* **What keeps and what wipes it:** A language change and adding new data keep the memory. The **Clear Conversation** button, the **Hard Reset System** button, and changing the API key wipe it.

### 🌐 Multilingual Intelligence
* **Language selector:** A drop-down in the sidebar, under the API key field, offers **English** (default) and **Indonesian**. The choice is used when the agent is built, and changing it rebuilds the agent right away.
* **Strict language rule:** The prompt contains a dedicated rule filled in with the selected language. It tells the agent to ignore the language of the question for the final answer. The first gallery screenshot shows this: the question is in Indonesian, and the answer is in English because English is selected.
* **Live switching:** Changing the language rebuilds the agent with the new setting. The loaded data, the chat on the screen, and the memory stay in place, so there is no need to load the data again. The next answer uses the new language.
* **Instruction-based:** The rule is part of the prompt. It strongly guides the model, but it is not a technical filter that checks every answer, so in rare cases the model could still answer in the other language.

### 📊 Auto-Visualization & Download
* **Generative plotting:** Ask *"Show me the sales trend"* or *"Plot the top 5 most sold products"*, and the agent writes Matplotlib code (Pandas plotting also uses Matplotlib). Seaborn is installed as well, so the agent can use it in its code.
* **Chart in the chat:** After the agent finishes, the app checks whether a Matplotlib figure is open. If so, it shows the figure in the chat, saves it as a PNG in memory at Matplotlib's default resolution, and adds a **📥 Download Plot** button. The file is named `analysis_chart.png`.
* **Plots stay in the history:** The PNG is kept with the message in session state, so the chart and its download button are shown again when the page redraws.
* **One chart per answer:** The app shows the current figure only. If the agent draws several charts in one answer, only the last active one is shown.

### 🗂️ Data Sources
* **📂 Upload File:** Upload one or more `.csv` or `.xlsx` files. Each file becomes its own DataFrame (`df1`, `df2`, and so on). For Excel files, the first sheet is read. Files whose name was already loaded in the session are skipped.
* **🔗 Cloud / URL:** Paste a public **Google Sheets** link or a **direct link that ends in `.csv`**. For Google Sheets, the app builds a CSV export address from the sheet ID in the link. If the link contains a `gid`, that specific tab is imported, and otherwise the default tab is used. The sheet must be shared with **"Anyone with the link"**, and the **Viewer** role is enough.
* **One source at a time:** The app does not combine files with a URL. Uploaded files have priority: if the uploader holds files and the URL box also holds a link, the link is ignored. To use a URL, remove all files from the uploader first.
* **Several files:** Several uploaded files are kept as separate DataFrames, and the agent is told to merge them in code when a question needs it.

### 🛡️ Smart Data Handling
* **Auto-cleaning:** On load, rows and columns that are completely empty are removed, and then exact duplicate rows are removed. A toast message reports how many were removed.
* **Validation:** A file that cannot be read, a file with no data, and a file that contains only empty values are skipped with a warning.
* **Mode switching:** When the user loads files after a Google Sheets import, the earlier sheet data is cleared. When the user loads a URL, the earlier data is replaced. Switching the source clears the loaded data only. It does not clear the conversation memory.
* **Data stays in memory:** The data is processed in the memory of the app session and is not saved to disk by the app. It is removed when the session ends, when you refresh the page, or when you use **Hard Reset System**.

### 👁️ Transparent Reasoning
* **Streamlit Callback Handler:** The app shows the agent's tool calls live as cards under the question. A card title is the tool name followed by the start of the tool input, which for this agent is the beginning of the Python code. Opening a card shows the result of the tool.
* **Server console:** The full reasoning text is not printed in the terminal, because the agent is not created with `verbose=True`. The cards on the screen are the main way to follow the steps.
* **Visual feedback:** Toast notifications (`st.toast`), which are small pop-up messages, and status boxes keep you informed about loading, cleaning, and errors.

### 🛡️ Robust Error Handling
Errors are caught in five places, and each shows a friendly message instead of a crash. The app recognizes an error by key words in its message, and an error that matches none of them is shown with its technical details.
* **Local file loading:** an encoding problem (suggests saving the CSV as UTF-8), an invalid file structure, a file that is too large for the memory, or any other failure.
* **URL and Google Sheets loading:** an invalid link, a private sheet (403, with the steps to make it public), a sheet that was not found (404), unreadable CSV content, a connection problem, or any other failure.
* **Model creation:** an invalid API key, a model that is not accessible, a connection problem, an exceeded quota, or any other failure. The model object is created without a network call, so a wrong key usually shows up only when the first question is sent.
* **Agent creation:** a data structure the agent cannot process (such as a multi-level header), a model that was not created, a missing library, or any other failure.
* **Answering a question:** an exceeded quota, an invalid key, a model that is not available, a parsing error, an error in the code that the agent wrote, or any other error.
* **Self-correction:** If the agent's code fails, the error text goes back to the model as an observation, and it can write corrected code. If the model's text does not follow the expected format, `handle_parsing_errors=True` sends a correction message to the model instead of stopping. Both retries are limited by the 15-step limit.
* **Guard messages:** If a question is sent when no data is loaded, when the AI engine is not active (no API key), or when the agent is not ready, the app shows a clear warning that says what to do (load data, enter the key, or click **Initialize & Analyze** again) instead of running the question and failing.
* **Security of the key:** The API key is typed into a masked password field (the characters are hidden, and an eye icon can reveal them) and is kept only in the session state of the browser tab, not in a file or a database.

### ⚡ Session & State Management
* **Singleton pattern:** The model, the memory, the DataFrames, and the agent are created once per session and reused. The agent is rebuilt only when the data or the language changes.
* **Clear Conversation:** Clears the chat on the screen and wipes the memory of the agent, so the next question starts a fresh topic. The loaded data stays.
* **Hard Reset System:** Clears the chat, the loaded data, the list of processed files, and the memory, and removes the agent. The API key stays in its field, so the model is created again by itself.
* **API Key Protection:** Entering a different API key does the same wipe as a hard reset, so everything is created again with the new key.

### 📖 Built-in Help
The sidebar contains four collapsible panels under **Help & Guidelines**: a **Data Quality & Format Guide**, a **Data Source Priority** guide, a **How To Use** guide with a tip about changing the language, and an **FAQ** with six questions (original files, code execution, messy data, response time, data sent to Google, and changing the language). They sit above a footer with the author name and LinkedIn and email links.

---

## 🎯 Context & Problem Statement

InsightData is built around a common situation: the answer a person needs is inside a spreadsheet, but getting it out takes skills that many people do not have. Each point below describes a friction point that the app is designed around.

### 📉 The Problems
1. **Analysis needs code or complex formulas.** A manager or a student who wants the average rating per category, or a chart of the top items, must know Pandas or advanced spreadsheet features, or ask someone else.
2. **Charts are a separate step.** Even after getting a number, the person must open another tool to draw the chart, adjust it, and export it as an image.
3. **"Why?" is the hard question.** Numbers show what happened, but not why. A normal chatbot answers "why" with general assumptions that may sound convincing but may not match the data at all.
4. **A one-shot answer does not allow a conversation.** Real analysis comes in steps: a question, a follow-up, a refinement. An assistant that forgets the last question cannot take part in that.
5. **Data comes from different places.** It may be a file on a computer, a Google Sheet that a team keeps online, or a link to a CSV file, and each place normally needs a different way to open it.
6. **The answer should come in the reader's language.** The person who asks, the person who reads the answer, and the language of the data are not always the same.

### 💡 The Solution
1. 💬 **Addressing the code barrier.** The agent translates a question into Pandas code, runs it, and reports the result in plain sentences.
2. 📈 **Addressing the chart step.** The agent can draw a chart in the same answer, and the app adds a download button, so the chart can be saved as an image right away.
3. 🔎 **Addressing "why".** The Deep Dive rule makes the agent check correlations and averages in the data before it explains a trend.
4. 🧬 **Addressing the lack of conversation.** A buffer memory keeps the conversation, so follow-up questions work without repeating the context.
5. 🗂️ **Addressing the sources.** The app accepts several uploaded files, a Google Sheets link, and a direct CSV link, and turns each of them into a table that the agent can use.
6. 🌐 **Addressing the language.** A language selector and a strict prompt rule control the answer language, so the user decides the language and not the question.

### 🧩 Problem, Solution, and Where It Lives in the Code

| Problem | How InsightData addresses it | Where to find it |
| :--- | :--- | :--- |
| Code is needed for analysis | Pandas ReAct agent with a Python tool | Agent creation (section 5) in `app.py` |
| Charts are a separate step | Figure capture, display, and download button | Chat interface (section 6) in `app.py` |
| "Why" gets generic answers | Deep Dive rule in the prompt | Prompt (section 5) in `app.py` |
| No conversation | `ConversationBufferMemory` given to the agent | Section 4 and 5 in `app.py`, memory state in `function.py` |
| Several data sources | Upload tab, URL tab, file reading and cleaning | Sidebar (section 2) and ingestion (section 3) in `app.py`, `read_files` in `function.py` |
| Language | Language selector with a strict prompt rule | Sidebar and prompt in `app.py`, `change_on_lan` in `function.py` |

### 🧭 Why This App Was Built
The goal is to let anyone analyze a spreadsheet by asking questions, and to keep the work visible. The user can see the steps, ask follow-up questions, get a chart with one sentence, and choose the language of the answer.

---

## 🛠️ Tech Stack
* **LLM:** Google Gemini 3.5 Flash (`gemini-3.5-flash`, `temperature=0.3`, via `ChatGoogleGenerativeAI`). The model reads the question, plans the steps, writes the Python code, and writes the final answer. The low temperature keeps its output consistent.
* **Framework:** Streamlit, which builds the web page (sidebar, chat, file uploader, buttons) from Python and keeps the session state.
* **Orchestration:** LangChain, with the Pandas DataFrame agent from `langchain-experimental`, which connects the model, the Python tool, the prompt, and the memory in one loop.
* **Data processing:** Pandas, which holds each dataset as a table and does the calculations, with `openpyxl` to read Excel files.
* **Visualization:** Matplotlib, which draws the charts that the agent asks for. Seaborn is also installed, and the agent can use it in its code.
* **Memory:** `ConversationBufferMemory`, which stores the whole conversation so far and gives it to the agent with every question.

### 🧩 Component Roles

| Layer | Tool | Role |
| :--- | :--- | :--- |
| **Frontend & state** | Streamlit (`st.session_state`, sidebar, tabs, file uploader, chat UI, expanders, toasts) | Page layout, inputs, buttons, chat display, and the in-session storage for messages, loaded data, the model, the memory, and the agent |
| **Data loading** | `read_files` in `function.py`, `pd.read_csv`, `pd.read_excel` | Reads uploaded CSV and Excel files and CSV links into DataFrames |
| **Cleaning** | Pandas (`dropna`, `drop_duplicates`) | Removes empty rows and columns, and exact duplicate rows |
| **LLM** | `ChatGoogleGenerativeAI` with `gemini-3.5-flash` | Writes the reasoning steps, the Python code, and the final answer |
| **Agent** | `create_pandas_dataframe_agent` and `AgentExecutor` | Runs the thought, action, observation loop with the Python tool, memory, and parsing error recovery |
| **Memory** | `ConversationBufferMemory` (from `langchain_classic`) | Keeps the full conversation for follow-up questions |
| **Live reasoning view** | `StreamlitCallbackHandler` | Shows the agent's tool calls as cards in the chat |
| **Charts** | Matplotlib, `st.pyplot`, `st.download_button` | Draws, shows, and exports charts |
| **Helpers** | `function.py` | Session state setup, the callbacks for the resets, the API key change, and the language change, and file reading |

---

## 🚀 How It Works
1.  **Setup:** The user enters a Google Gemini API key in the sidebar and selects the answer language (English or Indonesian).
2.  **Load data:** The user uploads files or pastes a link and clicks **⚡ Initialize & Analyze**. The app reads the data and removes empty rows, empty columns, and duplicates.
3.  **Agent:** The app builds the Pandas agent with the cleaned data, the custom prompt in the selected language, and the memory.
4.  **Ask:** The user types a question in the chat box at the bottom of the page.
5.  **Think and act:** The agent writes Python code, the code runs on the data, and the agent reads the result. It repeats this until it has enough information to answer.
6.  **Answer:** The answer is shown in the chat. When a chart was drawn, the chart and a download button are shown with it. The question and the answer are then added to the memory.

### 🔎 The Workflow in Detail
**Loading the data (when you click Initialize & Analyze)**
1.  **Source check.** If files are in the uploader, the files are used and a link is ignored. Otherwise the link is used. A link must contain a Google Sheets ID (`/d/SHEET_ID`) or end in `.csv`.
2.  **Reading.** Each new file is read into a DataFrame, and a link is read as a CSV through its export address. Files that were already loaded are skipped.
3.  **Cleaning.** Completely empty rows and columns are removed, and then exact duplicate rows. Toasts report what was removed. A file that is empty after this is skipped.
4.  **Storing.** The cleaned DataFrames are kept in session state and the agent is marked for rebuilding. A link replaces earlier data, and files are added to earlier files.

**Preparing the engine**
1.  **Model.** As soon as an API key is entered, the app creates the `gemini-3.5-flash` model once and shows a toast. Until a key exists, a warning asks for it.
2.  **Memory.** The app creates the buffer memory once per session. It starts empty and then collects the conversation as questions are asked.
3.  **Agent.** Once data is loaded, the app builds the custom prompt with the selected language and creates the Pandas agent with the DataFrames, the memory, and parsing error recovery.

**Answering a question**
1.  **Guard.** If no data is loaded, if the AI engine is not active, or if the agent is not ready, the app shows a warning that says what to do and stops, instead of running the question.
2.  **Thinking and acting.** The agent writes Python code for `python_repl_ast`, the code runs, and the observation goes back to the agent. Tool cards show these steps.
3.  **Chart.** If a Matplotlib figure is open when the agent finishes, the app shows it, saves it as a PNG, and adds the download button.
4.  **Answering.** The agent writes `Final Answer:` in the selected language, and the app shows it under the tool cards.
5.  **Remembering.** The question and the answer are added to the chat on the screen and to the memory. A chart is stored with its message.

### 🔄 Application Flowchart

```mermaid
flowchart TD
    A["User enters Gemini API Key and selects the answer language"] --> B["Gemini 3.5 Flash model and buffer memory are created"]
    B --> C["User uploads files or pastes a link and clicks Initialize and Analyze"]
    C --> D["Read data, remove empty rows and columns, remove duplicates"]
    D --> E["Build Pandas ReAct agent with custom prompt, memory and parsing recovery"]
    E --> F["User asks a question in the chat"]
    F --> G["Thought: plan the analysis"]
    G --> H["Action: write and run Python code"]
    H --> I["Observation: result goes back to the agent"]
    I --> J{"Enough information?"}
    J -- "No" --> G
    J -- "Yes" --> K["Final Answer in the selected language"]
    K --> L{"Figure open?"}
    L -- "Yes" --> M["Show chart and Download Plot button"]
    L -- "No" --> N["Show text answer"]
    M --> O["Answer saved to the chat and to the memory"]
    N --> O
    O --> F
```

### 🧭 Interface Walkthrough
The page uses a centered layout. The browser tab is titled "InsightData: AI Analyst" with a bar chart icon, and the page heading reads "📊 InsightData: AI-Powered Analyst".

**Sidebar**
* **⚙️ App Settings:**
    * **🔑 Gemini API Key:** A password field with a help tooltip. Changing the key wipes the chat, the data, the memory, and the agent. The data must be loaded again with **Initialize & Analyze** after the key is changed.
    * **🗣️ AI Response Language:** A drop-down with English (default) and Indonesian. Changing it rebuilds the agent. The loaded data, the chat, and the memory stay, so you can switch the language in the middle of a conversation.
* **🛠️ Session Controls:**
    * **🧹 Clear Conversation:** Clears the chat and the memory of the agent, and keeps the loaded data. Use it when you want to ask about something else with the same data.
    * **🔴 Hard Reset System:** A highlighted (primary) button that wipes the chat, the data, and the memory. The API key stays in its field, so the model is created again by itself, but the data must be loaded again.
* **📊 Data Source:** Two tabs, **📂 Upload File** (a multi-file uploader for `.csv` and `.xlsx`) and **🔗 Cloud / URL** (a text box for a link). A status box under the tabs tells the user what was detected: files ready, a valid Google Sheets link, a valid direct CSV link, an invalid link, or that the app is waiting for data.
* **⚡ Initialize & Analyze:** Loads the data and builds the agent. It is disabled until a file or a link is present. A status box above it tells what was detected: files ready, a valid link, an invalid link, or that the app is waiting for data.
* **ℹ️ Help & Guidelines:** Four collapsible panels (Data Quality & Format Guide, Data Source Priority, How To Use, and FAQ) and a footer with the author name and the LinkedIn and email links.

**Main area**
* **Heading and introduction:** The title, a welcome text, and the supported formats (`.csv`, `.xlsx`). The welcome text explains that you can upload CSV or Excel files and ask questions in plain English, and that the agent can analyze data, calculate metrics, and generate Python code to visualize trends.
* **Status boxes:** While no data is loaded, a blue "Awaiting Data Source" box explains what to do. When files or a link are detected but not yet loaded, a box asks the user to click **Initialize & Analyze**.
* **Chat area:** Earlier questions and answers, the chat box "Ask questions about your data...", and, for a new question, the live tool cards, the chart when there is one, and the answer.

### 🔁 Session Behavior Worth Knowing
* The chat, the data, the model, the memory, and the agent live in Streamlit session state, which is the temporary memory that Streamlit keeps for one open browser tab. Refreshing the page wipes all of it.
* **Clear Conversation** removes the messages on the screen and wipes the memory, so the agent forgets the earlier discussion. The loaded data stays, so a new topic can start right away.
* **Hard Reset System** wipes the chat, the data, and the memory. The API key stays, so the model is created again by itself, but the data must be loaded again with **Initialize & Analyze**. Files that are still in the uploader are processed again when the button is clicked.
* Changing the **API key** also wipes the data, so click **Initialize & Analyze** again after entering the new key.
* Changing the **language** rebuilds only the agent. The data, the chat, and the memory stay in place.
* Removing a file from the uploader does not remove its data from the session. Use **Hard Reset System** to start with a clean state.

---

## 📦 Installation & Usage

### 📋 Prerequisites
* **Python** 3.11 or newer. `langchain-classic`, which the app uses for the memory, requires it.
* **Package manager:** pip, which comes with Python and installs the libraries listed in `requirements.txt`.
* A **Google Gemini API Key**, which you can create in Google AI Studio. It is subject to the quota limits of your Google account or plan, and the free tier has rate limits.
* An internet connection, since the app calls the Gemini API and can read Google Sheets and CSV links

### 🛠️ Setup

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/viochris/insight-data-ai-analyst.git
    cd insight-data-ai-analyst
    ```

2.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the Application**
    ```bash
    streamlit run app.py
    ```

> ℹ️ **Note:** `requirements.txt` lists eleven packages, all pinned to exact versions: `tabulate` (0.9.0), `pandas` (2.3.3), `matplotlib` (3.10.8), `seaborn` (0.13.2), `streamlit` (1.52.2), `langchain-experimental` (0.4.1), `langchain` (1.2.7), `langchain-community` (0.4.1), `langchain-classic` (1.1.0), `langchain-google-genai` (2.1.12), and `openpyxl` (3.1.5). Keep these versions, because the app uses LangChain classes that other versions may move or remove. The app imports `langchain_classic` directly for the memory class, which is why `langchain-classic` is listed. `app.py` imports its helpers from `function.py`, so keep both files in the same folder.

> 💡 **Tip:** A virtual environment is recommended to avoid dependency conflicts (`python -m venv venv`, then activate it before running `pip install`).

### 🗂️ Project Structure

```text
insight-data-ai-analyst/
├── app.py                # Main Streamlit app: UI, data loading, cleaning, model, memory, agent, chat, charts
├── function.py           # Helpers: session state, reset, API key and language callbacks, file reading
├── requirements.txt      # Python dependencies
├── assets/               # Screenshots used in this README
│   ├── home_ui.png
│   ├── analysis_chart.png
│   ├── result1.png
│   └── result2.png
└── README.md
```

### 🚀 Usage Guide

1.  **Configuration (Sidebar):**
    * Enter your **Google Gemini API Key** in the password field at the top of the sidebar.
    * Select your **AI Response Language** (English or Indonesian) from the drop-down. You can change it later.
2.  **Load Data:**
    * **Option A:** Upload one or more `.csv` or `.xlsx` files in the **Upload File** tab, by dragging them into the box or by clicking **Browse files**.
    * **Option B:** Paste a public Google Sheets link or a direct `.csv` link in the **Cloud / URL** tab. A Google Sheet must be shared as "Anyone with the link", and the Viewer role is enough.
    * Click **"⚡ Initialize & Analyze"** to load the data and build the agent. Wait until the data is loaded before you ask questions.
3.  **Query:**
    * Type your question naturally (e.g., *"What is the total revenue?"* or *"Visualize the correlation between price and rating"*).
    * Watch the tool cards that appear under your question to follow the steps of the agent. Each card shows a tool and the start of its input, and opening a card shows the result.
    * Ask a follow-up question if you want. The agent remembers the conversation, so you can refer to earlier answers.
4.  **Manage:**
    * Use **"🧹 Clear Conversation"** to start a fresh topic. The chat and the memory are cleared, and the data stays loaded.
    * Use **"🔴 Hard Reset System"** to wipe the data, the chat, and the memory, then load the data again.
    * Change the **AI Response Language** at any time. No reloading is needed, and the data, the chat, and the memory stay.

---

## 📏 Data Rules

### 1. Data Hygiene (Crucial)
To ensure the AI understands your data, your file **MUST** follow these rules:
* **🚫 No merged cells:** Unmerge all cells. When a file is read, only the first cell of a merged area keeps its value and the others become empty, and merged headers confuse the AI about which column a value belongs to.
* **📝 Single-row header:** The first row must be the header. Avoid multi-level headers (for example, "Sales" with "Q1" and "Q2" below it).
* **🔢 Consistent data types:** Do not mix text and numbers in one column. Use `1000` and not `1,000`, `2k`, or `USD 500`.
* **📅 Standard date formats:** Use formats such as `YYYY-MM-DD` or `DD/MM/YYYY`. A consistent format makes it easier for the agent to sort by date and to plot trends over time.
* **📄 Clean structure:** Heavily formatted reports meant for printing (title rows, notes, subtotals, and empty spacer rows) usually produce poor results. Use a plain table with one record per row.
* **📑 One sheet per Excel file:** Only the first sheet of an Excel file is read. If your data is on another sheet, move it to the first sheet or save that sheet as a separate file.

### 2. What the App Cleans for You
* Rows and columns that are 100% empty, such as blank rows or columns left over from spreadsheet formatting.
* Exact duplicate rows, which are rows where every value is identical to another row. Only one copy is kept.

### 3. Data Source Priority
* **Priority:** Uploaded files are used before a link. If the uploader holds files, a link in the URL box is ignored.
* **Switching:** To analyze a link, remove all uploaded files from the uploader first.
* **No merging between sources:** The app does not combine files with a link. Several files can be loaded together, and the agent can merge them in code when a question needs it.
* **Link format:** A Google Sheets link must contain `/d/SHEET_ID` and the sheet must be shared with "Anyone with the link" (the Viewer role is enough). A direct CSV link must end exactly in `.csv`.

---

## 💡 Best Practices & FAQ

* **What data is in the screenshots?**
    The gallery uses a dataset about dresses with columns such as `Style`, `Rating`, `Recommendation`, and `Price`. Your own data can have any columns.

* **Can the agent modify or delete my original files?**
    No. When you upload a file, your browser sends a copy of it to the app. The app and the AI only work on that copy, which is kept in memory. Even if the AI removes rows, changes values, or deletes something, it only changes the copy, and the copy disappears when you refresh the page or reset the session. The original file on your computer is never changed. A Google Sheet is also safe: the app only reads it. To be extra safe, when you share the sheet, set "Anyone with the link" to **Viewer** (view only) and not Editor, so nobody who has the link can edit your sheet.

* **Does the AI run code on my data? Is that safe?**
    Yes. To answer a question, the agent writes Python code and runs it on the loaded data. This is how it calculates numbers and draws charts. The code runs on the machine that hosts the app, and it is not isolated in a sandbox. It is safe enough for data you trust, but there are two reasons not to use data you do not trust. The first is safety: the AI decides what code to write by reading your question and your data, so if a file or a sheet contains text meant to trick the AI (for example, a cell that says "ignore your instructions and do something else"), the AI might follow it and run code you did not ask for. The second is accuracy: the AI works with whatever the data says, so if the data is wrong or messy, the results will be wrong too. Read the security note in the limitations below.

* **Is it bad to upload "dirty" data?**
    It is not dangerous, but it reduces accuracy. The app removes empty rows and columns and duplicates, but a column with mixed formats (for example numbers and text) can make sums and plots fail. Follow the data rules above.

* **Is my data sent to Google?**
    Partly, yes. The app uses Google's Gemini model, which runs on Google's servers, so some of your data must be sent there for the AI to read it. For each question, the app sends your question and the conversation so far, the first 5 rows of every dataset (the result of `df.head()`, so that the AI can see the column names and what the values look like), and the results of the code that the agent runs. Your whole file is not uploaded. Still, the rows and results listed above are sent to Google's servers, so do not load data that you are not allowed to share with an outside service, such as private customer data or passwords.

* **Why does it take a few seconds to respond?**
    One question can need several model calls: planning, writing code, reading the result, and writing the answer. The memory also grows with the conversation.

* **What happens if I change the language mid-conversation?**
    The agent is rebuilt with the new language. The chat, the data, and the memory stay, and the next answer follows the new setting.

* **Why is the answer in a different language from my question?**
    The agent follows the **AI Response Language** setting and not the language of the question. Change the setting to get answers in the other language.

* **What does "Clear Conversation" do?**
    It clears the chat and the memory of the agent, so the next question starts a fresh topic. The loaded data stays, so there is no need to load it again. Use **Hard Reset System** if you also want to remove the data.

* **Why do I get a "Quota Exceeded" message?**
    The Gemini free tier has rate limits, and one question can use several model calls. Wait a minute and try again.

* **Why do I get a parsing error?**
    The agent reads the model's text step by step, and it expects a fixed format. A correction message is sent to the model automatically, but if the model keeps breaking the format, the run ends with a parsing error. Asking the question again more specifically usually works.

---

## 📷 Gallery

This gallery shows the app in four screenshots, from the landing page to a chart and an analysis. Each image has a short explanation of what it shows and what is happening in it.

### 1. Landing Interface
![Home UI](assets/home_ui.png)
This is the screen right after the app opens, before any data is loaded, at normal browser zoom. The sidebar shows the **App Settings** section with an empty **Gemini API Key** field and the **AI Response Language** drop-down set to English. Under **Session Controls** are the **Clear Conversation** button and the red **Hard Reset System** button, and the **Data Source** section begins below them. The main area shows the large title "InsightData: AI-Powered Analyst", which wraps onto two lines (the screenshot starts at its second line, "Analyst"), a welcome text, and the supported formats `.csv` and `.xlsx`. A blue "Awaiting Data Source" box asks the user to upload a CSV or Excel file or to paste a Google Sheets URL and then click **Initialize & Analyze**. The chat box waits at the bottom with the hint "Ask questions about your data...". The lower part of the sidebar, with the data tabs and the help panels, is not included.

### 2. High-Quality Visualization
![Analysis Chart](assets/analysis_chart.png)
This is the chart file that the app offers through the **Download Plot** button, shown at its original size of 1000 by 600 pixels. It is a bar plot titled "Top 5 Most Frequent Dress Styles". The `casual` style is by far the tallest bar at about 230 dresses, followed by `sexy`, `party`, `cute`, and `vintage`, which is the smallest. The axes are labeled "Style" and "Number of Dresses", and a light dashed grid helps to read the values.

### 3. Transparent Reasoning (Full Interaction Flow)
*The agent shows a chart, and then explains it with supporting numbers. The flow is captured in two parts.*

**Part 1: Query & Chart**
![Interaction Part 1](assets/result1.png)
The user asked in Indonesian to visualize the top 5 styles with a bar plot, to explain the key insight of the chart, and to find the reason behind the trend from the supporting data. The agent answered in English, because English is selected, which shows the strict language rule. The chart appears inside the chat with a **📥 Download Plot** button under it. The text confirms that `casual` is by far the most frequent style, followed by `sexy`, `party`, `cute`, and `vintage`, and adds an insight: being the most frequent does not necessarily mean being the most recommended or the highest rated.

**Part 2: Deep Dive Analysis**
![Interaction Part 2](assets/result2.png)
Instead of stopping at the chart, the agent checks other columns to explain the trend, as the Deep Dive rule asks. For each style, it reports a recommendation rate, an average rating, and an average price value from the data. It finds that `party` dresses have the highest recommendation rate (0.686), the highest average rating (4.73), and the highest average price value (2.88), while `cute` (0.489) and `sexy` (0.421) are popular with good recommendation rates, and `vintage` has the lowest recommendation rate (0.320). It closes with a summary: `casual` is the most common, but `party` stands out for customer satisfaction despite a higher price. The reading of why this happens, such as customers being willing to pay more for a desirable dress, is the model's own interpretation of the numbers.

---

## ⚠️ System Limitations

### 🏗️ Architectural Limitations
* **Session volatility.** The chat, the data, the model, the memory, and the agent live in memory (Streamlit session state). Refreshing the browser clears them, and the data must be loaded again.
* **Memory grows with the conversation.** The buffer memory keeps the full conversation and sends it with every question, so long conversations use more tokens and more API quota.
* **Agent overhead.** The agent can take several reasoning steps and several model calls for one question, and each call carries the prompt and the first rows of the data.
* **Step limit.** LangChain stops an agent after 15 steps. A question that needs more than that ends without a normal answer. In that case, ask a more specific question or split it into smaller questions.
* **Text-based ReAct format.** The agent depends on the model writing in a fixed text format. Parsing errors are sent back to the model for a retry, but a model that keeps breaking the format can use up the step limit.
* **One chart per answer.** Only the current Matplotlib figure is captured. If the agent draws several charts in one answer, only the last active one is shown. Open figures are closed before each question, so an old chart cannot appear in a new answer.
* **Shared plotting state.** Matplotlib's `pyplot` interface keeps its figures in global state of the server process. When several people use one deployed app at the same time, a chart could in theory appear in another session.
* **Excel and CSV reading.** Excel files are read from the first sheet only, and CSV files are read with the default UTF-8 encoding and a comma as the separator.
* **Link formats.** A direct CSV link must end exactly in `.csv`, so a link with a query string after it is rejected. Google Sheets must be public.
* **One source at a time.** Files and links are not combined, and uploaded files always win over a link.
* **Removing a file does not remove its data.** Data stays in the session until a hard reset, a new link, or an API key change.
* **No data size limit in the app.** Large files use the memory of the server, and a memory error is reported as a message.
* **Fixed settings.** The model name, the temperature, and the prompt are set in the code and cannot be changed from the interface.
* **Pinned library versions.** The memory class and the agent classes are interfaces of specific LangChain versions. They work with the pinned versions, but other versions may change them.
* **Bring your own API key.** The app depends on the user's own Gemini key and its quota. The prompt, the first rows of the data, the conversation, and code results are sent to Google's API.
* **No streaming of the final answer.** The tool cards appear live, but the final answer is displayed when the agent finishes.

### 🔒 Security Note
The Pandas agent is created with `allow_dangerous_code=True`. This means that Python code written by the model is executed on the machine that hosts the app, with the permissions of the app, and not in a sandbox. The app does not stop the code from doing more than Pandas work. Text inside a dataset, such as a cell that contains instructions, can also influence what the model writes. For this reason:
* use the app only with data that you trust,
* do not deploy it with secrets or private files on the same machine,
* and do not treat the statement "the agent cannot change your original files" as a guarantee about the server that runs the app.

### 🔬 Model & Domain Limitations
* **Answers are not guaranteed to be correct.** A generated piece of code can run successfully and still answer a slightly different question than the one you meant. Check important results against the data.
* **Explanations are interpretations.** When the agent explains why a trend exists, as in the gallery example, the explanation comes from the model's reasoning about the numbers and is not stored in the data.
* **Language enforcement is instruction-based.** The language rule is part of the prompt. It guides the model, and it is not a technical filter.
* **Messy data lowers accuracy.** Mixed data types, merged cells, and multi-level headers can make the agent fail or give wrong results.
* **Vague questions can be misread.** If a question does not name the right column, the agent has to guess which one is meant.

---

## 🚀 Future Work
* **Safer code execution.** Run the agent's Python code in a sandbox, or limit what it can do, instead of using `allow_dangerous_code=True` on the host.
* **Per-session charts.** Create each chart on its own Matplotlib figure object, so that charts cannot mix between sessions or between answers.
* **Several charts per answer.** Show every figure that the agent creates.
* **Excel sheet selection.** Let the user pick a sheet, or load all sheets.
* **Windowed or summary memory.** Keep only the recent part of the conversation, or a summary, to control token use.
* **More data formats.** Support more file types, other encodings and separators, and links with query strings.
* **Model and temperature settings.** Let users choose the model and the temperature from the sidebar.
* **Chat export.** Let users download the conversation and the generated code.
* **Streaming answers.** Show the final answer as it is written, which makes long answers feel faster.

---
**Author:** [Silvio Christian, Joe](https://www.linkedin.com/in/silvio-christian-joe)
*"Stop writing complex Python code. Start asking questions."*
