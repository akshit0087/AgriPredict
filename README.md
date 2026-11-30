# 🌾 AgriPredict — Smart Crop Advisor for Uttar Pradesh
### एग्रीप्रेडिक्ट — उत्तर प्रदेश के लिए स्मार्ट फ़सल सलाहकार

A bilingual (**English / हिंदी**) Streamlit app that recommends which crop to sow in a district and season, and predicts yield, revenue and profit with machine learning.

**Pages:** 🏠 Home · 🌱 Crop Recommendation · 📈 Yield & Profit Calculator · 🗺️ Data Insights · 🤖 Model Performance · ℹ️ About & Method

---

## ✨ What it does

| Feature | Details |
|---|---|
| **Season-aware recommendation** | Compares only the crops grown in the chosen season (Kharif: Rice, Maize, Arhar · Rabi: Wheat, Potato, Mustard). |
| **Money, not just tonnes** | Yield × expected price − cultivation cost = profit per hectare and for *your* land (acre or hectare). |
| **Climate fit & risk** | Climate fit (0–100) compares your weather with each crop's best past harvests. Risk (Low/Medium/High) comes from yield and price swings, profit margin and money invested. Also shows the profit in a bad year (1 in 10). |
| **Your priority** | Balanced · Maximum profit · Low risk · Best climate fit. Each one changes the scoring weights. |
| **Explained answers** | Every crop comes with "Why" reasons and "Watch out" warnings, e.g. low rainfall → plan irrigation. |
| **Forecast ranges** | Every yield comes with an 80% likely range, built from past prediction errors. |
| **Editable assumptions** | Override expected prices and cultivation costs per crop. |
| **What-if analysis** | See how yield changes as rainfall, temperature or humidity changes. |
| **Insights** | District map, district ranking, yield and price trends, season weather by district. |
| **Model transparency** | Five models compared with repeated cross-validation, a 2024 "future" test, a baseline, feature importance and error by crop. |
| **Bilingual UI** | Full English and Hindi. Switching language keeps all your inputs. Indian number format (₹2.50 lakh / लाख). |
| **Downloads** | Recommendation report and cleaned dataset as CSV (opens correctly in Excel, Hindi included). |

## 🔧 Improvements over the previous version

| Area | Before | Now |
|---|---|---|
| Recommendation logic | Ranked all 6 crops by raw t/ha, so **Potato always won**, even in Kharif | Season-aware ranking on profit + climate fit + safety |
| Missing yields (7 rows) | Filled with the overall median (a potato row got ~2 t/ha) | Dropped: these rows are corrupted (production/area = 0.2 for every crop) |
| Missing weather | Filled with the year-round median (a Kharif temperature in a Rabi row) | Filled with the same district + season median |
| Farm size | User's 1 ha fed into a model trained on 5,000–30,000 ha district areas | Model queried at a typical district area, result applied per hectare to your land |
| Price as a yield feature | Used (price doesn't cause yield, and isn't known at sowing) | Removed from the yield model; used only for profit |
| Model scale | Raw yield, so errors were dominated by potato | Log-yield, so errors are comparable across crops |
| Evaluation | Single 80/20 split | Repeated 5-fold CV (×3) + train-2019–23/test-2024 + crop-average baseline + within-crop R² |
| Encoding | Manual `get_dummies` + column re-indexing | scikit-learn `Pipeline` + `OneHotEncoder(handle_unknown="ignore")` |
| Model file | Breaks if scikit-learn version differs | Auto-retrains when the data or scikit-learn version changes |
| UI | English only, single page | Bilingual, 6 pages, cards, charts, map, downloads |

**Results (Linear Regression on log-yield, selected automatically):** CV MAPE ≈ 5.8% and 2024 test MAPE ≈ 5.7%, against 6.5% / 6.9% for the crop-average baseline. MAE halved from 0.61 to 0.32 t/ha, mostly thanks to the cleaning fixes. Plain R² is ~0.99 but that is inflated by the potato vs mustard gap; the **within-crop R²** on 2024 is 0.32, which the app shows and explains.

---

## 📁 Project structure

```
AgriPredict/
├── app.py                    # Streamlit app (all pages)
├── train_models.py           # Train & evaluate models from ./data
├── agripredict/
│   ├── config.py             # Paths, crop metadata, costs, coordinates, weights
│   ├── data.py               # Loading, cleaning, merging, lookup tables
│   ├── modeling.py           # Pipelines, CV, hold-out, intervals, save/load
│   ├── recommend.py          # Recommendation engine + what-if analysis
│   ├── i18n.py               # English / Hindi text
│   └── ui.py                 # CSS theme, cards, number formatting
├── data/                     # Raw CSVs (crop production, weather, market prices)
├── models/                   # Generated model files (git-ignored, auto-created)
├── tests/                    # pytest: core logic + headless UI tests
├── .streamlit/config.toml    # Theme
├── .vscode/                  # Run/debug configs, tasks, recommended extensions
├── requirements.txt          # App dependencies
├── requirements-dev.txt      # + pytest
├── run_app.bat / run_app.sh  # One-click start (Windows / macOS-Linux)
└── README.md
```

---

## 🚀 Run it in VS Code

**Prerequisites:** Python 3.10+ ([python.org](https://www.python.org/downloads/)), VS Code with the **Python** extension (VS Code will suggest it when you open the folder).

1. Unzip and open the **`AgriPredict`** folder in VS Code (*File → Open Folder…*).
2. Open the terminal (*Terminal → New Terminal*) and create a virtual environment:

   **macOS / Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements-dev.txt
   ```
   **Windows (PowerShell)**
   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements-dev.txt
   ```
   > If PowerShell blocks activation, run once: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

3. Select the interpreter: `Ctrl/Cmd + Shift + P` → **Python: Select Interpreter** → choose the one inside `.venv`.
4. Start the app (any one):
   - Terminal: `streamlit run app.py`
   - Run & Debug panel (`Ctrl/Cmd + Shift + D`) → **▶ Run AgriPredict (Streamlit)** → F5 (breakpoints work)
   - `Ctrl/Cmd + Shift + B` runs the default **Run AgriPredict** task
5. Your browser opens at **http://localhost:8501**. On first launch the models train automatically (~10–20 s).

**Without VS Code:** double-click `run_app.bat` (Windows) or run `./run_app.sh` (macOS/Linux). They create `.venv`, install packages and start the app.

### Other commands
```bash
python train_models.py   # retrain + print metrics (also available in the app: Model Performance → Retrain)
pytest -q                # 23 tests: data cleaning, models, recommender, translations, every page in both languages
```

---

## 🌐 Start fresh on your own GitHub repository

This project ships **without any git history or remote**. Push it to a new repository under your own account.

**1. Create an empty repo on GitHub:** go to <https://github.com/new>, name it `AgriPredict`, and **don't** add a README, .gitignore or license (the project already has them).

**2. In the VS Code terminal, inside the `AgriPredict` folder:**

macOS / Linux:
```bash
rm -rf .git                                   # remove any old history, if present
git init -b main
git config user.name  "Kunsh Kakkar"          # this repo only, so it won't use anyone else's identity
git config user.email "your-email@example.com"  # the email on your GitHub account
git add .
git commit -m "AgriPredict: bilingual crop recommendation & yield prediction app"
git remote add origin https://github.com/kunsh-kakkar/AgriPredict.git
git push -u origin main
```

Windows (PowerShell): same commands, but replace the first line with:
```powershell
if (Test-Path .git) { Remove-Item -Recurse -Force .git }
```

**Check it's connected to *your* repo:** `git remote -v` should show only `kunsh-kakkar/AgriPredict`. If an old remote appears, run `git remote remove origin` and add yours again.

**If the push uses someone else's GitHub login** (saved on a shared computer), clear the saved credential, then push again and sign in as yourself:
- **Windows:** Control Panel → Credential Manager → Windows Credentials → remove `git:https://github.com`
- **macOS:** Keychain Access → search `github.com` → delete the entry
- Or with GitHub CLI: `gh auth logout` then `gh auth login`

**Alternative with GitHub CLI** (creates the repo and pushes in one step):
```bash
git init -b main && git add . && git commit -m "Initial commit"
gh repo create AgriPredict --public --source=. --remote=origin --push
```

### Deploy for free on Streamlit Community Cloud
1. Push to GitHub as above.
2. Go to <https://share.streamlit.io> → **Create app** → choose `kunsh-kakkar/AgriPredict`, branch `main`, main file `app.py` → **Deploy**.
3. The first load trains the models automatically.

---

## 🧮 How the recommendation works

- **Profit / ha** = predicted yield (t/ha) × 10 quintals/t × expected price (₹/quintal) − cultivation cost (₹/ha)
- **Expected price** = each district's price trend projected to the sowing year (kept within −20% / +25% of the last observed price). Editable.
- **Climate fit (0–100)** = how close your rainfall, temperature and humidity are to the conditions of the crop's best-yielding 25% of past records.
- **Risk (0–100)** = 40% revenue volatility (yield + price swings) + 40% thin profit margin + 20% money invested.
- **Score** = weighted mix of profit, climate fit and safety. Weights (profit / climate / safety): Balanced 45/35/20 · Max profit 70/20/10 · Low risk 25/30/45 · Climate fit 20/60/20.

## ⚠️ Limitations
- Prototype data for 10 districts × 6 crops, 2019–2024. These are not official statistics.
- Soil, irrigation, seed variety, pests and MSP are not in the dataset.
- Default cultivation costs are rough illustrative figures. Enter your own for real decisions.
- Planning support only. Check with your local Krishi Vigyan Kendra before big decisions.

---

## 🇮🇳 हिंदी में त्वरित शुरुआत

1. फ़ोल्डर को VS Code में खोलें।
2. टर्मिनल में: `python -m venv .venv` → वातावरण सक्रिय करें → `pip install -r requirements.txt`
3. ऐप चलाएँ: `streamlit run app.py` (या Windows पर `run_app.bat` पर डबल-क्लिक करें)
4. ब्राउज़र में **http://localhost:8501** खुलेगा। साइडबार में **हिंदी** चुनें।

**ऐप क्या करता है:** आपके ज़िले, मौसम, ज़मीन और मौसम की जानकारी से हर फ़सल की उपज, आमदनी, लागत, मुनाफ़ा, जलवायु अनुकूलता और जोखिम निकालकर सबसे अच्छी फ़सल सुझाता है, और कारण व चेतावनियाँ सरल भाषा में बताता है।

**Built with:** Python · pandas · NumPy · scikit-learn · Streamlit · Plotly
