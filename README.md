# Sovereign Agentic AI Workbench

A Streamlit application that combines a document summary, CSV analysis and image observations into one downloadable report. Each agent can also answer questions about its input.

## Run locally on Windows

Install Python with pip and Ollama. Open PowerShell in the folder containing `app.py`. For a fresh installation, run these commands.

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
ollama list
```

Check the model names in `llm.py` and `image_agent.py`. If a configured model is missing, run `ollama pull` followed by its exact name. Image analysis requires a vision-capable model. Keep Ollama running while using the app.

```powershell
.\venv\Scripts\python.exe -m streamlit run app.py
```

Open the local URL printed in the terminal. Keep the same browser tab open while working through the agents.

## Generate a report

| Workspace | Input | Action |
| --- | --- | --- |
| Document Agent | PDF with selectable text or TXT | Generate AI Summary |
| Data Agent | CSV with headers and data rows | Generate AI Insights |
| Image Agent | PNG, JPG or JPEG | Analyze Image |

Choose related files for a meaningful comparison. For example, use a written summary of job postings, a CSV of skill counts and a bar chart of the same counts.

When the progress indicator shows **3 of 3 agents ready**, open **Multi-Agent Workflow** and select **Generate Combined Report**. Compare the report with the source files, then download it as a text file. Use **Reset workflow** and confirm to clear the session results.

## Project files

- `app.py` manages navigation, uploads, progress and downloads.
- `document_agent.py`, `data_agent.py` and `image_agent.py` process the three input types.
- `coordinator_agent.py` combines the agent outputs.
- `llm.py` handles model requests.
- `requirements.txt` lists Python dependencies.

## Troubleshooting

- If analysis fails, check that Ollama is running and the configured models appear in `ollama list`.
- If an agent is pending, run its analysis button after uploading the file. Opening another browser tab starts a separate session.
- If a CSV fails to load, check that it has a header and at least one data row.
- A hosted instance needs access to a model service from the host. A local Streamlit URL only supports local testing.

AI-generated reports can misread charts or overstate conclusions. Verify numerical claims before using a report. For example, three rows of aggregated skill counts do not establish how many unique jobs were reviewed.
