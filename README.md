# HawkerSmart

**Predict | Prevent | Measure | Reward**

HawkerSmart helps a Singapore hawker stall cook closer to what customers will buy. It reads past sales, suggests how many plates to prepare, and then records what was cooked, sold, and left over.

This is a student project. A 12-year-old should be able to run it, explain it, and demonstrate it.

> The past sales in `sample_historical_sales.csv` are **demonstration data**. They were made for practice. They are not real records from a hawker centre.

---

## Contents

1. [What the app does](#what-the-app-does)
2. [There is no database](#there-is-no-database)
3. [Install and run](#install-and-run)
4. [Project files](#project-files)
5. [The five tabs](#the-five-tabs)
6. [Weather cards](#weather-cards)
7. [How a prediction is made](#how-a-prediction-is-made)
8. [Smaller first rice portion](#smaller-first-rice-portion)
9. [Two kinds of waste](#two-kinds-of-waste)
10. [CSV files](#csv-files)
11. [Competition demonstration](#competition-demonstration)
12. [Test checklist](#test-checklist)
13. [Words you might hear](#words-you-might-hear)
14. [What is not in Phase 1](#what-is-not-in-phase-1)

---

## What the app does

Hawkers often decide how much food to cook from experience. Too much food becomes waste. Too little food means missed sales.

Phase 1 does these jobs:

| | Job |
| --- | --- |
| 1 | Predict how many plates customers may buy. |
| 2 | Suggest how many plates to prepare for every dish. |
| 3 | Let staff record what they cooked and sold. |
| 4 | Suggest a smaller first rice portion. The customer can ask for more. |
| 5 | Show waste, estimated cost, and estimated sales. |
| 6 | Keep stall waste and hawker-centre waste in two separate reports. |
| 7 | Save and reload the tables as CSV files. |

In this phase, **Reward** means food and money saved. Customer points, plate-scanning cameras, and sensors are future ideas. They are not in this app.

---

## There is no database

HawkerSmart does not use SQLite, MySQL, Firebase, or any other database.

- While the app is open, numbers live in `st.session_state`. That is short-term memory for this browser tab.
- To keep numbers, download a CSV file. A CSV file is a table you can open in Excel.
- Next time, upload that CSV file in **Settings**.

> **Session data is temporary. Download your CSV files before closing or restarting the application if you want to keep your records.**

Closing the browser tab or stopping Streamlit clears the memory. The sample sales file loads again next time. The plates you typed are gone unless you saved the CSV.

---

## Install and run

You need **Python 3.10 or newer**, and an internet connection so the app can read public holiday and weather reports.

```bash
pip install -r requirements.txt
streamlit run app.py
```

On Windows you can also use:

```bash
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

Then open the local address Streamlit prints, usually [http://localhost:8501](http://localhost:8501).

The packages are Streamlit, Pandas, NumPy, scikit-learn, and Plotly.

---

## Project files

| File | What it is |
| --- | --- |
| `app.py` | Starts the app and draws the five tabs. |
| `data_model.py` | The prediction maths. |
| `public_data.py` | Public holidays and weather. |
| `core.py` | Memory for this browser session. |
| `helpers.py` | Shared colours, cards, and CSV helpers. |
| `screens/` | Staff, owner, centre operator, waste, and settings screens. |
| `sample_historical_sales.csv` | 687 practice sales rows, from 16 Nov 2026 to 4 Dec 2026. |
| `requirements.txt` | The Python packages to install. |
| `README.md` | This guide. |

---

## The five tabs

The app uses top tabs. There is no sidebar. **Staff Dashboard** is the first tab and the page that opens.

| Tab | Colour | What you do there |
| --- | --- | --- |
| 1. Staff Dashboard | Green | See a cooking suggestion for every dish, the rice idea, and record prepared and sold plates. |
| 2. Owner Dashboard | Green cards, orange or red alerts | See totals, waste percentage, estimated money, and charts. |
| 3. Centre Operator | Orange | Type the hawker centre’s total food waste in kilograms. |
| 4. Waste Analysis | Orange and red | See stall waste in plates. These plates are not added to the operator’s kilograms. |
| 5. Settings | Grey | Set the menu, sales file, model, hawker centres, weather, and calendar. |

---

## Weather cards

On the Staff Dashboard, the weather report shows **12 hours**:

| Group | What it shows |
| --- | --- |
| **4 hours before** | The four hours before the current hour. |
| **Now** | The current hour, in a green box. |
| **Next hours** | The next seven hours. |

Each card shows the time, the weather, and the temperature.

For today, the cooking numbers use the weather in the green box. Past hours have already happened. Next hours are the forecast.

The hourly report comes from Open-Meteo at the hawker centre’s map position. Today’s area forecast also uses the National Environment Agency. A public holiday list comes from the Ministry of Manpower on data.gov.sg.

If you upload a weather file in Settings, the cooking numbers use that file instead of the live report.

---

## How a prediction is made

> Machine learning looks at previous sales and learns patterns. It uses those patterns to estimate how much food customers may buy in the future.

The model is a **random forest**. A random forest is a group of simple decision trees. Each tree looks at past sales and votes. The app averages those votes.

The trees can use:

- the day of the week
- whether the day is a weekend
- whether the day is a Friday
- whether the day is in the payday window (the 25th to the 2nd)
- the month
- the hawker centre
- the stall
- the meal period
- the food item

The number they learn to estimate is **quantity sold**.

After that guess, HawkerSmart reads the weather and the calendar. Those two lists can raise or lower the number.

### Weather

| Weather | What it does to the guess |
| --- | --- |
| Sunny | No change. |
| Cloudy | Multiply by 0.95. |
| Rain | Multiply by 0.85. Fewer people walk to the centre. |
| Heavy rain | Multiply by 0.70. |
| Hot | Multiply by 1.05. |

### Calendar

| Event | What it does to the guess |
| --- | --- |
| Public holiday | Breakfast × 0.75, lunch × 0.70, dinner × 0.80. Offices are closed, so fewer people buy lunch. |
| School holiday | Weekday lunch × 0.90 and weekday dinner × 1.05. Saturday and Sunday stay as they are, because weekends are already in the sales pattern. |
| Festival | Breakfast × 1.05, lunch × 1.08, dinner × 1.10. |
| Centre event | Lunch × 1.08, dinner × 1.12. |

If it is **raining on a public holiday**, the estimate is also multiplied by **0.80**.

If two events fall on the same day, HawkerSmart uses the one that changes the plates the most.

The safety buffer is applied after these changes. If the weather or calendar changes the number, the Prediction Method says `ML + weather`, `ML + calendar`, or both. Average and Baseline stay honest. They are never renamed to ML.

The app does **not** show an accuracy percentage. It does not run a separate test that would prove how close the guesses are. Treat the numbers as a guide and keep your own judgement.

### When it says ML

A dish uses machine learning only when both of these are true:

- the sales table has at least **30** rows, so the forest can train
- this stall has at least **5** past sales for that dish and that meal

### When it does not say ML

The Prediction Method column tells the truth.

| Method | Meaning |
| --- | --- |
| ML | The forest made this estimate, and the weather and calendar did not change it. |
| ML + weather | The forest made the estimate, then the weather changed it. |
| ML + calendar | The forest made the estimate, then a calendar event changed it. |
| ML + weather + calendar | The forest made the estimate, then both the weather and a calendar event changed it. |
| Average | There is some history, but not 5 rows. The number is the average of those rows. This is not ML. |
| Baseline | There is no history for this stall, dish, and meal. The number comes from Usual daily demand in Settings. This is not ML. |
| Mixed | Full Day added meals that used different methods. |

Average, Baseline, and Mixed can also be followed by `+ weather` or `+ calendar`. That still means the starting number was not a machine-learning prediction.

Usual daily demand is for a whole day. Breakfast, Lunch, or Dinner uses about one third of that number. Full Day uses the whole number.

### The green cooking number

```text
Recommended preparation = predicted demand × (1 + safety buffer)
```

The app then rounds **up** to a whole plate.

A 5% buffer means “cook 5% extra, just in case.”

| Predicted plates | Buffer | Plates to cook |
| --- | --- | --- |
| 86 | 5% | 91 |
| 48 | 5% | 51 |
| 100 | 0% | 100 |

You can check this in Settings with **Check the preparation formula**.

Full Day adds Breakfast, Lunch, and Dinner first, then applies the buffer once.

### Practice stalls

| Stall | What you should see at lunch |
| --- | --- |
| Ah Seng Chicken Rice | Enough history. Every dish can say ML. |
| Uncle Tan's Kitchen | Enough history. Every dish can say ML. |
| Mei Ling Noodles | Chicken Rice says Average, because there are only 3 past lunches. The other dishes say Baseline. |
| Green Garden Vegetarian | No history. Every dish says Baseline. |

The sample dates run from 16 November 2026 to 4 December 2026. The prediction date starts on today.

Saturday lunch is busier than Monday lunch in the practice file, so the ML numbers can change when you change the date.

---

## Smaller first rice portion

On the Staff Dashboard, under the prediction table, the stall can set:

| Setting | Default |
| --- | --- |
| Standard rice portion | 150 grams |
| Suggested starting portion | 120 grams |

The difference is 30 grams. The potential saving multiplies that difference by the predicted portions of dishes marked **Includes rice**.

This is optional. It is not a compulsory serving size. Customers can ask for more rice. The saving is an estimate until the stall tests it, because some people will ask for more.

---

## Two kinds of waste

Stall waste comes from plates:

```text
Waste quantity = prepared − sold
Waste percentage = waste quantity / prepared × 100
```

If prepared is 0, the percentage is left blank so the app does not divide by zero.

Centre waste is a separate operator report in kilograms. The hawker-centre operator types it on the **Centre Operator** tab. It is stored in `st.session_state["centre_waste_log"]`.

Do not add the two totals together. They can describe the same food, and the units are different: plates and kilograms. Each report has its own CSV download.

---

## CSV files

You can download:

1. Historical sales
2. Daily preparation and sales
3. Stall-level waste
4. Centre-wide waste reports
5. Menu configuration
6. Weather report
7. Calendar events

**Settings** is the place to upload a file you saved earlier. Uploading preparation records also restores stall waste, because waste is calculated from prepared and sold. Centre reports stay in their own upload.

Required sales columns are `Date`, `Item`, and `Sold`. Optional columns are `Prepared`, `Hawker_Centre`, `Stall`, and `Meal_Period`. A template button is in Settings.

---

## Competition demonstration

About four minutes. Say this, then do the clicks.

1. “HawkerSmart helps a stall cook closer to what customers will buy. The motto is Predict, Prevent, Measure, Reward.”
2. Open the app. Point out that Staff Dashboard is the first screen and there is no sidebar.
3. Leave the centre on Maxwell Food Centre, the stall on Ah Seng Chicken Rice, the meal on Lunch, and the safety buffer on 5%.
4. Point at the weather cards. “These 12 hours are the 4 hours before now, the current hour, and the next hours. The green box is now.”
5. “The table lists every dish. The forest learned from the practice sales. If there is enough history, the method says ML. If there is not enough history, it says Average or Baseline, and it does not pretend that is machine learning.”
6. Point at one green number and say the buffer formula: predicted plates times 1.05, then round up.
7. Optional: switch the stall to Mei Ling Noodles, show Average and Baseline, then switch back to Ah Seng.
8. In **Record Today's Food Preparation and Sales**, type prepared and sold plates for two or three dishes. Sold must not be higher than prepared. Press **Save preparation and sales**.
9. “Unsold food is prepared minus sold. Red means those plates were not sold.”
10. Open **Owner Dashboard**. “These cards and charts use the plates we just saved. The money is an estimate from the costs in Settings.”
11. On the Staff Dashboard, point at the rice cards. “We can suggest 120 grams of rice first instead of 150. The customer can ask for more. The kilogram saving is an estimate.”
12. If the green weather box says Rain, say: “Rain multiplies the guess by 0.85, because fewer people walk to the centre.”
13. If today is a public holiday, say: “A public holiday lowers the lunch guess, because offices are closed.”
14. Open **Waste Analysis** and show that stall waste is in plates. Then open **Centre Operator** and save a centre report, for example 12.5 kg. “These kilograms stay in a separate log so we do not count the same food twice.”
15. Download a CSV and say: “The memory is temporary. This file is how we keep the records.”

---

## Test checklist

- [ ] Exactly five top tabs, in the order Staff, Owner, Centre Operator, Waste Analysis, Settings
- [ ] Staff Dashboard opens first
- [ ] No sidebar is visible
- [ ] Every switched-on dish appears in the prediction table
- [ ] Ah Seng lunch rows say ML when the weather and calendar do not change the number
- [ ] Mei Ling Chicken Rice says Average, and Mei Ling’s other dishes say Baseline
- [ ] Recommended plates match predicted × (1 + buffer), rounded up
- [ ] Actual prepared, sold, and unsold show a dash before anything is saved
- [ ] Several dishes can be saved together
- [ ] Saving the same dish again updates the old row
- [ ] Sold cannot be greater than prepared, and negative numbers are rejected
- [ ] Owner Dashboard changes after a save
- [ ] Rice portion cards on the Staff Dashboard show 150 g, 120 g, a 30 g difference, and an estimated saving
- [ ] Weather cards show 4 hours before, the current hour, and the next 7 hours
- [ ] The green weather box is the current hour
- [ ] Stall waste stays on Waste Analysis, and centre kilograms are entered only on Centre Operator
- [ ] Stall waste and centre waste stay in separate downloads
- [ ] Historical sales, preparation, stall waste, centre waste, and menu CSV files download
- [ ] Uploading a preparation CSV and a centre CSV brings those records back
- [ ] The sample file is described as demonstration data
- [ ] The screen says session data is temporary
- [ ] No database file or database code is used
- [ ] `streamlit run app.py` starts without an error

---

## Words you might hear

| Word | Simple meaning |
| --- | --- |
| Prediction | A careful estimate from past patterns |
| Safety buffer | Extra plates cooked just in case |
| Baseline | The usual number you typed, used when history is missing |
| Session | The time this browser tab stays open |
| CSV | A plain table file |
| Random forest | Many small decision trees that vote |
| Payday window | The 25th to the 2nd, when more people may have just been paid |

---

## What is not in Phase 1

Plate-scanning AI, customer reward points, IoT sensors, and ESP32 hardware are future ideas. They are not needed for this phase.
