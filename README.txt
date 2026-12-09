GlassSmart AI — classroom prototype

FILES
- app.py: Streamlit glass quote calculator and simulated dispatch dashboard
- glass_requests.csv: 90 fictional customer requests (30 Quote, 30 Repair, 30 Replacement)
- requirements.txt: Python packages
- Speaker_Script.txt: suggested presentation script
- GlassSmart_AI_Presentation.pptx: 8-slide project presentation

RUN ON WINDOWS
1. Keep all files in the same folder.
2. Open Command Prompt or Thonny's system shell in that folder.
3. Create a virtual environment (recommended):
   python -m venv .venv
4. Install packages:
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
5. Launch:
   .\.venv\Scripts\python.exe -m streamlit run app.py
6. Open the local URL shown in the terminal, usually http://localhost:8501.

PRICING
The app uses editable sample assumptions in app.py. These are not verified supplier prices,
market averages, or a contractor's actual costs. Replace them with approved business rates
before any real use. The displayed quote is an early estimate only.

IMPORTANT
This is a simulation. It does not contact customers, dispatch real employees, place orders,
or guarantee a final installed price. A qualified glass professional must verify dimensions,
site conditions, product specifications, and applicable safety/building-code requirements.
The CSV contains fictional practice data, not customer records.
