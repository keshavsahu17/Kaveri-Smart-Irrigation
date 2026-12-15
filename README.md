# Kaveri Smart Irrigation

ITM Skills University · Agentic AI Foundations · MCA Semester 1  
Keshav Sahu · Roll No. 55

A 25-acre sugarcane farm aims for 32% to 40% soil moisture. Each morning, the controller can apply 20 mm of water or skip. This project compares two fixed rules over seven days and designs a learning agent.

## Start on a Mac

Unzip the project, then open the Kaveri folder in VS Code. Choose **Terminal → New Terminal**. The Python program uses only the standard library. Run these commands one at a time.

```bash
python3 main.py
python3 main.py --try 31 59
python3 main.py --try 31 60 --rate 85
python3 -m unittest -v
```

For a visual demonstration, double-click `Demo.html` in Finder. Select D7, focus the rain forecast slider and press the left arrow once to move from 60% to 59%. Watch the deliberative decision and the weekly totals change. Use **Reset week** to restore the case data.

The HTML demo uses JavaScript and its own copy of the seven readings so it can open offline. Changes to sliders stay in the current page. The Python program reads the CSV independently.

## What each file does

| File | What to show |
| --- | --- |
| `field_data.csv` | Seven readings from Table 5.1. Each row is one morning plus the rain measured later. |
| `main.py` | The rules, weekly totals, cost comparison and terminal interface. |
| `test_main.py` | Eight automated checks for the rules, totals and boundary conditions. |
| `Demo.html` | Optional interactive version for changing the inputs and explaining a decision. |
| `Kaveri_Report.pdf` | Tasks 5.1 to 5.5, the block diagram and the recommendation. |
| `Kaveri_Viva.pdf` | One-minute introduction, demo sequence and practice answers. |

## Rebuild the decision logic from scratch

Try this exercise in a separate file called `practice.py` in the same folder. Keep the complete version in `main.py` for comparison.

### 1. Start with D7

Write down what the agent knows before it acts. It sees 31% soil moisture and a 60% rain forecast. Actual rain is still unknown.

```python
def reactive(moisture):
    return moisture < 32

def deliberative(moisture, forecast):
    return moisture < 32 and forecast < 60

print(reactive(31))           # True means irrigate
print(deliberative(31, 60))   # False means skip
```

Run `python3 practice.py`. Change 60 to 59 and run again. Both rules now return True. Change the moisture to exactly 32 in both calls. Both rules skip because 32 is already at the lower end of the target range.

### 2. Repeat the decision for the week

Append this code to the same file. Read each row, decide, then use actual rain to check waste. The two controllers see the same given mornings. There is no formula in the case for predicting tomorrow's soil moisture from today's rain or pumping.

```python
import csv

with open("field_data.csv", encoding="utf-8") as source:
    days = list(csv.DictReader(source))

for controller in ["Reactive", "Deliberative"]:
    water = 0
    waste = 0
    for row in days:
        m = int(row["moisture_pct"])
        f = int(row["forecast_pct"])
        if controller == "Reactive":
            irrigate = reactive(m)
        else:
            irrigate = deliberative(m, f)

        if irrigate:
            water += 20
            if int(row["actual_rain_mm"]) >= 10:
                waste += 1
        print(row["day"], "Irrigate" if irrigate else "Skip")

    cost = water * 1.80 * 25
    print(controller, water, "mm", waste, "wasted", cost, "rupees")
```

Predict which days trigger pumping before running the file.

| Rule | Pump runs | Water applied | Wasted | Farm pumping cost |
| --- | --- | --- | --- | --- |
| Reactive | D1, D5, D7 | 60 mm | 1 on D5 | ₹2,700 |
| Deliberative | D1 | 20 mm | 0 | ₹900 |

On D2 there was 18 mm of rain, but neither controller irrigated. On D7 the reactive controller irrigated, but only 9 mm fell. Neither case meets both waste conditions. On D3 the soil is above the target range at 41%, so adding water would not help.

### 3. Make a separate decision based on expected cost

Append the following dry-day example. Here p is a fraction. The program in `main.py` accepts percentages and converts them in `skip_cost`.

```python
pump = 20 * 1.80
loss = 160
threshold = 1 - pump / loss
p = 0.70
skip = (1 - p) * loss
print(f"Break-even probability = {threshold:.1%}")
print(f"Per acre, pump = Rs {pump:.2f}, expected skip loss = Rs {skip:.2f}")
```

Watering costs ₹36 per acre. When the soil is dry, skipping has a cost only if there is no rain. At a 70% chance of rain, there is a 30% chance of losing ₹160 per acre. The expected loss is ₹48. Watering has a ₹12 expected advantage per acre, or ₹300 for the farm. The later 9 mm of rain means skipping happened to avoid a loss on D7. The agent did not know that in the morning.

### 4. Explain calibration and learning

Calibration means checking how often rain actually occurred for similar forecasts. For forecasts of 60% or more, use the supplied group rate of 70%. The case gives no separate rate for an exact 60% forecast. Multiplying 60% by 70% would treat a group frequency as a scaling factor. There is no evidence for that operation. For optional trials below 60%, the demo keeps the raw forecast because no group rate was supplied.

The four components of a proposed learning agent are shown in the report. In a future implementation, the critic would record the rain outcome and cost. The learning element could divide rainy days by total days in each forecast group. The performance element would use the updated rate to choose an action. The problem generator would suggest a new grouping or policy to evaluate on earlier records before a field trial. The supplied 30-day summary does not give the raw counts, so this project uses the supplied rate directly.

## Quick checks before the viva

- **What changes with a different farm size?** The rupee totals scale with acres. The 77.5% threshold stays the same because both costs scale together.
- **Why does the 10 mm test differ from the stress test?** Waste requires at least 10 mm after watering. The case charges stress loss on a skipped dry day only if there is no rain at all.
- **What is a percept?** An observation available to the agent, such as the morning moisture reading.
- **What is the actuator?** The pump or valve that applies water.
- **What does rational mean?** Make the best decision in expectation with the information available at the time.
- **Which numbers are hypothetical?** The 85% history is a practice scenario. Run `python3 main.py --try 31 60 --rate 77.5` to show the exact tie.
