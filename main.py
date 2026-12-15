"""Kaveri Smart Irrigation, case 5. Run python3 main.py or python3 main.py --try 31 60."""

import argparse
import csv
from pathlib import Path

ACRES = 25
DOSE_MM = 20
PRICE_PER_MM = 1.80  # rupees per mm per acre
STRESS_LOSS = 160    # rupees per acre if a dry field is left unwatered and it stays rainless
DRY_LIMIT = 32
FORECAST_LIMIT = 60
WASTE_LIMIT_MM = 10
HIGH_GROUP_RATE = 70  # observed rain frequency for forecasts of 60% or higher

PUMP_COST = DOSE_MM * PRICE_PER_MM  # rupees per acre
BREAK_EVEN = 100 * (1 - PUMP_COST / STRESS_LOSS)


# Task 5.1. Both rules use only information available in the morning.
def reactive(moisture):
    return moisture < DRY_LIMIT


def deliberative(moisture, forecast):
    return moisture < DRY_LIMIT and forecast < FORECAST_LIMIT


def wasted(irrigated, actual_rain):
    return irrigated and actual_rain >= WASTE_LIMIT_MM


def action(irrigated):
    return "Irrigate" if irrigated else "Skip"


def read_week():
    path = Path(__file__).with_name("field_data.csv")
    with path.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            yield (row["day"], int(row["moisture_pct"]),
                   int(row["forecast_pct"]), int(row["actual_rain_mm"]))


# Tasks 5.1 and 5.2. Replay the same recorded mornings for both rules.
def simulate(days):
    totals = {"Reactive": {"mm": 0, "waste": 0}, "Deliberative": {"mm": 0, "waste": 0}}
    print("Day   Soil   Forecast   Rain     Reactive      Deliberative")
    for day, moisture, forecast, rain in days:
        choices = {"Reactive": reactive(moisture),
                   "Deliberative": deliberative(moisture, forecast)}
        print(f"{day}   {moisture:3}%      {forecast:3}%   {rain:3} mm    ", end="")
        for name, irrigate in choices.items():
            if irrigate:
                totals[name]["mm"] += DOSE_MM
            waste = wasted(irrigate, rain)
            if waste:
                totals[name]["waste"] += 1
            label = action(irrigate) + (" *" if waste else "")
            print(f"{label:<14}", end="")
        print()
    print("* Wasted irrigation means watering on a day with at least 10 mm of rain.\n")
    for name, result in totals.items():
        result["cost"] = result["mm"] * PRICE_PER_MM * ACRES
        print(f"{name:<14} {result['mm']} mm   {result['waste']} wasted   "
              f"Rs {result['cost']:,.0f} pumping cost")
    saved = totals["Reactive"]["cost"] - totals["Deliberative"]["cost"]
    print(f"Weekly pumping savings with the deliberative rule = Rs {saved:,.0f}")
    return totals


# Task 5.3. This is a separate cost comparison, not a change to the two rules.
def adjusted_probability(forecast, high_rate=HIGH_GROUP_RATE):
    # Below 60% no calibration data was supplied, so retain the raw forecast.
    return high_rate if forecast >= FORECAST_LIMIT else forecast


def skip_cost(rain_pct):
    return STRESS_LOSS * (100 - rain_pct) / 100


def cost_decision(moisture, rain_pct):
    if moisture >= DRY_LIMIT:
        return "Skip"
    if rain_pct == BREAK_EVEN:
        return "Tie"
    return "Skip" if rain_pct > BREAK_EVEN else "Irrigate"


def explain(moisture, forecast, high_rate=HIGH_GROUP_RATE):
    print(f"Soil {moisture:g}% | Rain forecast {forecast:g}%")
    print("Reactive       ", action(reactive(moisture)))
    print("Deliberative   ", action(deliberative(moisture, forecast)))
    if moisture >= DRY_LIMIT:
        print("Soil is at or above 32%. Skip. The dry-day cost test does not apply.")
        return
    estimate = adjusted_probability(forecast, high_rate)
    source = "raw forecast"
    if forecast >= FORECAST_LIMIT:
        source = "observed group rate" if high_rate == HIGH_GROUP_RATE else "hypothetical group rate"
    print(f"Rain estimate   {estimate:g}% ({source})")
    print(f"Per acre        Pump Rs {PUMP_COST:.2f} | Expected skip loss Rs {skip_cost(estimate):.2f}")
    print(f"Break-even      {BREAK_EVEN:g}% rain probability")
    print("Cost decision  ", cost_decision(moisture, estimate))


def percentage(value):
    number = float(value)
    if not 0 <= number <= 100:
        raise argparse.ArgumentTypeError("Use a percentage from 0 to 100.")
    return number


def main():
    parser = argparse.ArgumentParser(description="Compare Kaveri irrigation rules.")
    parser.add_argument("--try", nargs=2, type=percentage, dest="scenario",
                        metavar=("MOISTURE", "FORECAST"), help="Try a new morning in percent.")
    parser.add_argument("--rate", type=percentage, default=HIGH_GROUP_RATE,
                        help="Observed rain percentage in the forecast >= 60 group.")
    args = parser.parse_args()
    if args.scenario:
        explain(*args.scenario, high_rate=args.rate)
    else:
        days = list(read_week())
        print(f"KAVERI SMART IRRIGATION | {ACRES} acres | {DOSE_MM} mm per irrigation\n")
        simulate(days)
        day, moisture, forecast, _ = days[-1]
        print(f"\n{day} | Reconsider the morning decision")
        explain(moisture, forecast, args.rate)


if __name__ == "__main__":
    main()
