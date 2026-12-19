# HawkerSmart presenter script

**International Coding Showcase 2026–2027**

Theme: Empowering Eco-Coders: Harnessing Tech & AI for Climate Resilience

This sheet is for the 1 to 3 minute video. Say the lines in your own words. Change the inspiration so it is true for you.

---

## What the judges asked for

The video must:

- last at least **1 minute** and no more than **3 minutes**
- show **your face** and **your code**
- guide the judges through the project
- describe the project and the code
- say what inspired you
- say the purpose of the project

The project must address at least one of these four United Nations goals:

| Goal | Name |
| --- | --- |
| SDG 12 | Responsible Consumption and Production |
| SDG 13 | Climate Action |
| SDG 14 | Life Below Water |
| SDG 15 | Life on Land |

HawkerSmart’s main goal is **SDG 12**. Food that is cooked and not sold is wasted. Target 12.3 asks the world to cut food waste.

It also connects to **SDG 13**. When food is wasted, the water, energy, and work used to grow and cook it are wasted too. Rain and public holidays can change how many people come to a hawker centre, so the stall should not cook the same amount every day.

---

## Before you press record

1. Open HawkerSmart and leave it on **Staff Dashboard**.
2. Choose **Maxwell Food Centre**, **Ah Seng Chicken Rice**, and **Lunch**.
3. Open these code files in the editor, ready to click:
   - `app.py`
   - `data_model.py`
   - `screens/staff.py`
4. Practise once with a timer. Stop before 2 minutes 40 seconds so you stay under 3 minutes.
5. Zoom is the suggested way to record. Start the camera, share the screen, then press Record. Your face and the screen should both be visible.

Suggested timing:

| Time | What to show |
| --- | --- |
| 0:00–0:25 | Your face. Name, project, and the UN goal. |
| 0:25–0:50 | Your face. Inspiration and purpose. |
| 0:50–1:50 | Screen. Walk through the app. |
| 1:50–2:25 | Screen. Show the code and explain it simply. |
| 2:25–2:40 | Your face. One closing sentence. |

---

## Script

Read this as a guide. Do not rush. Point at the screen when the line says **Show**.

### 1. Opening

**Show:** your face, then the HawkerSmart title.

> Hello. My name is ________. My project is HawkerSmart. The motto is Predict, Prevent, Measure, Reward.
>
> It helps a Singapore hawker stall cook closer to what customers will buy, so less food is thrown away.
>
> This project is about United Nations Sustainable Development Goal 12, Responsible Consumption and Production. It also links to Goal 13, Climate Action, because wasted food also wastes the energy and work used to make it.

### 2. Inspiration and purpose

**Show:** your face. Use your own true reason. The lines below are only a starting point.

> I was inspired by hawker centres in Singapore. A stall often cooks from habit. If it cooks too much, food is left over. If it cooks too little, customers cannot buy a meal.
>
> The purpose of HawkerSmart is to give a small stall a simple tool. It predicts demand, suggests how many plates to cook, and then measures what was sold and what was wasted.

If your real inspiration is different, say that instead. For example, a visit to a hawker centre, leftover rice at home, or a school lesson about food waste.

### 3. Show the project

**Show:** Staff Dashboard.

> This is the Staff Dashboard. I choose the hawker centre, the stall, the date, and lunch.
>
> The weather cards show 4 hours before now, the current hour, and the next hours. Rain can mean fewer people walk to the centre, so the prediction can go down.
>
> The table lists every dish. The green number is how many plates to cook. It is the predicted demand plus a small safety buffer, then rounded up.
>
> The sample sales are practice data. They are not real records from a hawker centre.

**Show:** the rice section, if it is on the screen.

> For rice dishes, the stall can serve a smaller first portion. If the customer is still hungry, they can ask for more. That can save rice without forcing anyone to eat less.

**Show:** type prepared and sold for one dish, then press Save. Use numbers where sold is less than prepared, for example prepared 40 and sold 36.

> After lunch, the staff type what they cooked and what they sold. Unsold food is prepared minus sold.

**Show:** Waste Analysis, then Centre Operator.

> Waste Analysis shows stall waste in plates. The Centre Operator tab records the whole centre’s waste in kilograms. I keep those two reports separate, because adding them could count the same food twice.

### 4. Show the code

**Show:** `app.py`, the five tab names.

> This is Python. `app.py` starts the app and makes the five tabs: Staff, Owner, Centre Operator, Waste Analysis, and Settings.

**Show:** `data_model.py`, the line `RandomForestRegressor`.

> The prediction uses a random forest from scikit-learn. A random forest is many small decision trees. Each tree looks at past sales and votes. The app uses the average vote to estimate how many plates may be sold.
>
> It looks at the day of the week, the month, the stall, the meal, and the dish. If there is not enough history, the app says Average or Baseline. It does not call that machine learning.

**Show:** `recommended_plates` in `data_model.py`.

> This function adds the safety buffer and rounds up, so the stall never gets a fraction of a plate.

**Show:** the weather factors near the top of `data_model.py`, especially Rain `0.85`.

> After the first guess, the code checks the weather and the calendar. Rain multiplies the guess by 0.85. A public holiday can also change the number, because fewer office workers may come for lunch.

**Show:** `screens/staff.py` for a moment, the weather cards.

> This file draws the Staff Dashboard, including the weather cards for the past hours, the current hour, and the next hours.

### 5. Close

**Show:** your face.

> HawkerSmart does not use a database. Records stay in the app until I download a CSV file.
>
> The purpose is simple: help a hawker cook the right amount, waste less food, and take one small step for Goal 12. Thank you.

---

## Code lines worth pointing at

| File | What to point at | What to say |
| --- | --- | --- |
| `app.py` | The five tab names | These are the five screens. |
| `data_model.py` | `RandomForestRegressor` | This is the machine-learning model. |
| `data_model.py` | `recommended_plates` | This turns the prediction into plates to cook. |
| `data_model.py` | Rain `0.85` | Rain lowers the guess. |
| `screens/staff.py` | The weather card headings | These cards show the hours around now. |

You do not need to explain every file. Three clear code moments are enough.

---

## Words to avoid

- Do not say the sample sales are real hawker records.
- Do not say the prediction is a proven accuracy score. The app does not measure accuracy.
- Do not say the app has already reduced waste at a real stall, unless you actually tested it there.
- Do not say Goal 14 or Goal 15. This project is about food waste, not oceans or forests.

---

## After the recording

- Watch the video. Check that your face, the app, and the code are all visible.
- Check the length. It must be between 1 minute and 3 minutes. You may edit it.
- Python projects must be submitted as a **Replit** or **Google Colab** link. If you use Colab, anyone with the link must be able to view it.
- The project must be your own work. If an AI tool helped with any part of the code or this script, write that on the submission form. The competition asks you to disclose AI use.
- Submission deadline on the competition page: **10 January 2027, 6:00 pm Singapore time**.

Competition page: [International Coding Showcase 26/27](https://link.codinglab.co/ics2627)

UN goals: [Sustainable Development Goals](https://sdgs.un.org/goals)
