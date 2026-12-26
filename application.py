import math
import pickle
from pathlib import Path

import pandas as pd
from flask import Flask, render_template, request

application = Flask(__name__)
app = application
models = Path(__file__).resolve().parent / "models"
with (models / "ridge.pkl").open("rb") as file:
    ridge_model = pickle.load(file)
with (models / "scaler.pkl").open("rb") as file:
    standard_scaler = pickle.load(file)

# Label, unit or abbreviation, minimum, maximum, example
fields = {
    "Temperature": ("Temperature", "°C", -90, 60, 29),
    "RH": ("Relative humidity", "%", 0, 100, 57),
    "Ws": ("Wind speed", "km/h", 0, 500, 18),
    "Rain": ("Rainfall", "mm", 0, 2000, 0),
    "FFMC": ("Fine Fuel Moisture Code", "FFMC", 0, 101, 65.7),
    "DMC": ("Duff Moisture Code", "DMC", 0, 1000, 3.4),
    "ISI": ("Initial Spread Index", "ISI", 0, 1000, 1.3),
}
choices = {
    "Region": ("Region", ["Béjaïa", "Sidi Bel Abbès"]),
    "Classes": ("Observed fire status", ["No fire", "Fire"]),
}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/predictdata", methods=["GET", "POST"])
def predict_datapoint():
    errors = {}
    values = {}
    result = None
    status = 200
    if request.method == "POST":
        for key, (label, _, low, high, _) in fields.items():
            try:
                number = float(request.form.get(key, ""))
                if not low <= number <= high:
                    raise ValueError
                values[key] = number
            except ValueError:
                errors[key] = f"{label} must be between {low} and {high}."
        for key, (label, _) in choices.items():
            value = request.form.get(key)
            if value not in ("0", "1"):
                errors[key] = f"Select a valid {label.lower()}."
            else:
                values[key] = int(value)

        if errors:
            status = 400
        else:
            try:
                frame = pd.DataFrame([values], columns=standard_scaler.feature_names_in_)
                score = ridge_model.predict(standard_scaler.transform(frame))[0]
                if not math.isfinite(score):
                    raise ValueError("Non-finite prediction")
                result = f"{score:.2f}"
            except Exception:
                app.logger.exception("FWI prediction failed")
                errors["model"] = "The model could not calculate an estimate. Please try again later."
                status = 503

    return render_template("home.html", fields=fields, choices=choices,
                           errors=errors, result=result), status


if __name__ == "__main__":
    app.run()
