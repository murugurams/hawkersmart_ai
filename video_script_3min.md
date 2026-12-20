# HawkerSmart 3-minute video script

Say these lines in your own words. Put your real name in the first line. If your true inspiration is different, say that instead.

The video must stay under **3 minutes**. Practise with a timer and stop by **2 minutes 50 seconds**.

Show your face and your code. Python must be shown from Replit or Google Colab if that is what the competition asks.

---

## Assessment criteria this script is built to show

| Criterion | Weight | What the judges should see |
| --- | --- | --- |
| Code | 40% | Python, the libraries, and three real code moments: the random forest, the rain factor, and the plates-to-cook function. |
| Video Presentation | 15% | Face, clear speech, a timed path, and a short close. |
| Creativity & Originality | 25% | A hawker stall problem, weather and calendar, rice portions, and stall plates kept separate from centre kilograms. |
| Usability | 20% | Staff can choose a stall, see plates to cook, type prepared and sold, and read waste without a database. |

---

## Before you record

1. Open HawkerSmart on **Staff Dashboard**.
2. Choose **Maxwell Food Centre**, **Ah Seng Chicken Rice**, and **Lunch**.
3. Open these files, ready to click:
   - `app.py`
   - `data_model.py`
   - `public_data.py`
   - `screens/owner.py` or `screens/waste.py`
4. Have one dish ready so you can type prepared and sold, for example prepared **40** and sold **36**.

---

## Timing

| Time | Show | Purpose |
| --- | --- | --- |
| 0:00–0:22 | Face | Name, project, UN goals |
| 0:22–0:48 | Face | Inspiration and purpose |
| 0:48–1:30 | App | How the problem is solved in the app |
| 1:30–2:40 | Code | Python, libraries, and three code moments |
| 2:40–2:55 | Face | Close |

---

## Spoken script

### 1. Opening — face — 0:00

> Hello. My name is ________. My project is HawkerSmart: Predict, Prevent, Measure, Reward. It helps a hawker stall cook closer to real demand, for UN Goal 12 and Goal 13.

### 2. Inspiration and purpose — face — 0:22

> I was inspired by hawker centres. A stall often cooks from habit. Too much food is wasted. In 2025, Singapore generated 790,000 tonnes of food waste.
>
> The purpose is to cook the right amount, prevent waste, and measure what was left.

If your real inspiration is a visit, leftover rice, or a school lesson, say that true story in one sentence, then keep the purpose line.

### 3. How the app solves it — screen — 0:48

**Show:** Staff Dashboard.

> This is how the app solves it. I choose the stall and lunch. Weather cards show the hours around now. Rain can lower the cooking number. The green number is plates to prepare. For rice, serve 120 grams first. The customer can ask for more.

**Show:** type prepared 40 and sold 36.

> Staff type what they cooked and sold. Unsold food is prepared minus sold.

**Show:** Waste Analysis, then Centre Operator, then one Owner chart.

> Waste Analysis shows stall plates. Centre kilograms stay separate. The sample sales are practice data.

### 4. Code and libraries — screen — 1:30

**Show:** `app.py`, the five tabs.

> This is Python. `app.py` makes the five tabs.

**Show:** `requirements.txt`.

> Streamlit builds the screens. Pandas holds the sales table. NumPy helps with the numbers. scikit-learn trains the model. Plotly draws the charts. Python also reads public holiday and weather reports.

**Show:** `RandomForestRegressor` in `data_model.py`.

> A random forest is many decision trees. Each tree votes from past sales, and the app uses the average. It trains only with at least 30 sales. With too little history, it says Average or Baseline.

**Show:** Rain `0.85`, then `recommended_plates`.

> After the guess, rain multiplies demand by 0.85. Then this function adds the safety buffer and rounds up, so the stall gets whole plates.

### 5. Close — face — 2:40

> There is no database. Records stay until I download a CSV file. HawkerSmart is built for a hawker stall, to cook the right amount and waste less food. Thank you.

---

## Code lines to point at

| File | Point at | Say |
| --- | --- | --- |
| `app.py` | `st.tabs` and the five names | These are the five screens. |
| `data_model.py` | `RandomForestRegressor` | This is the machine-learning model. |
| `data_model.py` | Rain `0.85` | Rain lowers the guess. |
| `data_model.py` | `recommended_plates` | This turns the prediction into plates to cook. |
| `public_data.py` | The data.gov.sg or weather address | This reads public holiday and weather reports. |
| `screens/owner.py` or `screens/waste.py` | `st.plotly_chart` | Plotly draws the charts. |

You do not need to explain every file. These moments are enough for a 3-minute video.

---

## Words to avoid

- Do not say the sample sales are real hawker records.
- Do not say the prediction has a proven accuracy score. The app does not measure accuracy.
- Do not say the app has already reduced waste at a real stall, unless you actually tested it there.
- Do not say Goal 14 or Goal 15. This project is about food waste.
- Do not say the app uses a database.

---

## After recording

- Check that your face, the app, and the code are all visible.
- Check the length is between 1 minute and 3 minutes.
- If an AI tool helped with the code or this script, write that on the submission form.
