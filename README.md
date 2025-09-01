
# Walk & Calorie Tracker (Streamlit)

A tiny Streamlit app to log daily walking time and calories consumed, and estimate daily weight change.
It uses a simple model: **net calories = consumed − walking calories**, and assumes **7700 kcal ≈ 1 kg**.

---

## 1) Run locally (optional)

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open the URL shown in the terminal (usually http://localhost:8501).

---

## 2) Deploy on Streamlit Community Cloud (free URL)

1. Create a GitHub account (if needed): https://github.com
2. Make a new repo, e.g. `walk-calorie-tracker`.
3. Upload these files: `app.py` and `requirements.txt` (and this `README.md` if you like).
4. Go to https://share.streamlit.io and sign in with GitHub.
5. Click **New app** → select your repo + branch (usually `main`) + **file path** = `app.py`.
6. Click **Deploy**. Wait for build to finish; you'll get a public URL like:
   `https://your-username-walk-calorie-tracker.streamlit.app`
7. Open that URL on your phone—done.

### Updating the app
Edit files on GitHub and commit; Streamlit Cloud will auto-redeploy. Refresh the page to see changes.

---

## 3) Notes

- Pace → MET values (approx): Easy≈3.0, Brisk≈3.8, Very Brisk≈4.3.
- Calories burned formula: `MET * 3.5 * weight(kg) / 200 * minutes` (ACSM).
- Data is stored in session memory. Use **Download CSV** to keep your log and **Upload** later to restore.
- This app intentionally keeps the model simple (intake minus walking). It does **not** estimate total daily energy expenditure.
