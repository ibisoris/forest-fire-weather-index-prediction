# Forest Fire Weather Index Prediction

This Flask app estimates the **Fire Weather Index (FWI)** for a recorded day in northern Algeria. It uses Ridge regression to combine weather observations, fuel moisture codes, the initial spread index, region and observed fire status. The output is a continuous index value, not a probability of fire.

**Scope** — The model requires the day's fire status as an input. This makes it useful for studying historical observations, but it cannot provide an advance warning of a fire.

## Run locally

The app has been tested with Python 3.11.9 on Windows. From the project root, run these commands in PowerShell. Skip the first line if you already have a Python 3.11 environment in `.venv`.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python application.py
```

Open the [prediction form](http://127.0.0.1:5000/predictdata). The app loads the fitted scaler and Ridge model from `models/`, so you can try a prediction without running the notebooks. Both files were saved with scikit-learn 1.2.0.

## Try a prediction

Enter the first observation from the [cleaned dataset](data/processed/algerian_forest_fires_cleaned.csv) and select **Predict**.

| Form field | Meaning | Example |
| --- | --- | ---: |
| Temperature | Temperature in °C | 29 |
| RH | Relative humidity (%) | 57 |
| Ws | Wind speed (km/h) | 18 |
| Rain | Rainfall (mm) | 0 |
| FFMC | Fine Fuel Moisture Code | 65.7 |
| DMC | Duff Moisture Code | 3.4 |
| ISI | Initial Spread Index | 1.3 |
| Classes | 0 = no fire, 1 = fire | 0 |
| Region | 0 = Béjaïa, 1 = Sidi Bel Abbès | 0 |

The app returns approximately **0.6704 FWI**. The recorded value was **0.5**, a difference of about 0.17 index points.

## Model comparison

The [training notebook](notebooks/02_model_training.ipynb) uses 182 observations for training and 61 for testing (`test_size=0.25`, `random_state=42`). It removes date fields, encodes fire status and drops DC and BUI after checking training feature correlations at a threshold of 0.85. A standard scaler fitted on the training set transforms the remaining nine features.

The table shows the notebook's saved test results. Mean absolute error (MAE) measures the average absolute difference in FWI points. Lower MAE and higher R² indicate a closer fit.

| Model | MAE | R² |
| --- | ---: | ---: |
| Linear regression | 0.5468 | 0.9848 |
| **Ridge (Flask app)** | **0.5642** | **0.9843** |
| RidgeCV | 0.5642 | 0.9843 |
| LassoCV | 0.6200 | 0.9821 |
| ElasticNetCV | 0.6576 | 0.9814 |
| Lasso | 1.1332 | 0.9492 |
| ElasticNet | 1.8822 | 0.8753 |

Linear regression had the lowest test MAE, about 0.018 FWI points below Ridge. The random split evaluates observations from the same two regions and season. Performance on future seasons and other regions remains untested.

## Data and notebooks

Faroudja Abid's [Algerian Forest Fires dataset](https://doi.org/10.24432/C5KW4N) comes from the UCI Machine Learning Repository under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It covers 244 observations from June through September 2012. The cleaned CSV contains 243 observations after removing incomplete data, cleaning column names and adding region codes.

Select the project's Python environment as the notebook kernel. Both notebooks resolve paths from the project root or the `notebooks/` directory. The repository includes only the cleaned data in `data/processed/`.

1. [Exploratory analysis and feature engineering](notebooks/01_eda_feature_engineering.ipynb) examines missing values, distributions and correlations. To rerun it, download the [original data from UCI](https://archive.ics.uci.edu/dataset/547/algerian+forest+fires+dataset) and create `data/raw/` and save the extracted CSV as `data/raw/Algerian_forest_fires_dataset_UPDATE.csv`. Running the export cell overwrites the cleaned CSV.
2. [Model training](notebooks/02_model_training.ipynb) reads the included cleaned CSV directly. You can start here to compare the regressors without downloading the raw data.
