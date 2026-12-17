# Urban Mobility Data Explorer (CITYPULSE)

A dashboard for exploring New York City taxi trips from January to June 2016.

## What you need

- Python 3.10 or newer
- Git
- About 1 GB of free disk space
- An internet connection (for the maps and font)
- `train.csv` from the assignment's `train.zip`

## How to run the website on your computer

The website is not hosted online. The data is too big: the raw file has about 1.46 million trips, and neither it nor the database is stored in this repository. Each person runs the website on their own computer by cleaning the data, building the database and starting the server.

Run every command from the project folder (the one containing this README). On macOS or Linux, use `python3` if `python` is not found.

### 1. Get the code

```
git clone https://github.com/Lovella-ntl/Urban_Mobility_Data_Explorer.git
cd Urban_Mobility_Data_Explorer
```

If you already cloned it, run `git pull` inside the project folder instead.

### 2. Create a virtual environment and activate it

```
python -m venv .venv
```

| System | Command |
|---|---|
| Windows PowerShell | `.venv\Scripts\Activate.ps1` |
| Windows Git Bash | `source .venv/Scripts/activate` |
| macOS or Linux | `source .venv/bin/activate` |

The terminal line then starts with `(.venv)`. Activate it again each time you open a new terminal.

### 3. Install Flask

```
python -m pip install -r backend/database/requirements.txt
```

### 4. Add the data

Unzip the assignment's `train.zip`. In the project folder, create a folder `data`, a folder `train` inside it, and put `train.csv` there:

```
data/train/train.csv
```

### 5. Clean the data

```
python backend/data_processing/clean.py
```

This writes `data/processed/`. It ends by printing `Read 1,458,644 rows, kept 1,438,093, excluded 20,551` and the count for each reason.

### 6. Build the database

```
python backend/database/load_data.py
```

This writes `backend/database/urban_mobility.db`. It ends by printing the row counts and `broken relationships: 0`.

### 7. Start the server

```
python backend/api/app.py
```

This one command runs both the backend and the frontend. Keep the terminal open while you use the website.

### 8. Open the website

Go to http://127.0.0.1:5000. Do not open the HTML files directly or with VS Code Live Server, because the page then cannot load the data.

Press `Ctrl+C` in the terminal to stop the server.

Steps 1 to 6 are only needed once, and steps 5 and 6 can take several minutes. Next time, activate the virtual environment and start from step 7.

## Troubleshooting

| Problem | Fix |
|---|---|
| `No module named 'flask'` | Activate the virtual environment, then repeat step 3. |
| `FileNotFoundError` for `train.csv` | Check that the file is at `data/train/train.csv`. |
| `unable to open database file` | Run steps 5 and 6 first. |
| PowerShell will not run the activation script | Run `Set-ExecutionPolicy -Scope Process RemoteSigned`, then activate again. |
| `Could not load data` on the page | Start the server (step 7) and open http://127.0.0.1:5000, not port 5500. |
| The page shows another or an older copy | Stop any other server using port 5000. |

## Dashboard pages

| Page | What it shows |
|---|---|
| Overview | Headline figures, trips by weekday, trip durations, busy areas and latest trips; click the map to zoom into an area and see its figures |
| Trip Explorer | Filter, sort and page through trips; view one on a map; download the page as CSV |
| Time Analysis | Trips and average speed by hour, weekday and heatmap |
| Location Analysis | Busiest pickup and drop-off areas, and pickup clusters; click the map to zoom into an area and see its figures |
| Data Insights | Three findings calculated from the selected period |
| Dataset Info | The dataset, cleaning process, derived features and removed rows |

To send feedback, use **Contact** in the footer or open the [feedback form](https://form.jotform.com/263506167392057).

## Data processing

The cleaning script removes rows with missing or unreadable values, repeated trips, and:

| Rule for removal | Reason code |
|---|---|
| Passenger count outside 1 to 6 | `invalid_passenger_count` |
| Pickup or drop-off outside the New York box | `outside_nyc` |
| Duration under 1 minute or over 3 hours | `duration_too_short`, `duration_too_long` |
| Straight-line distance under 0.1 km | `distance_too_small` |
| Speed under 1 km/h or over 100 km/h | `speed_too_low`, `speed_too_high` |

It keeps 1,438,093 of 1,458,644 rows. Each removed row is logged with its reason.

Derived features: straight-line distance (haversine), speed, pickup hour, day of week and time of day.

The dataset has no fare, tip or payment fields.

## Project layout

| Folder | Contents |
|---|---|
| `backend/data_processing/` | Cleaning script and derived features |
| `backend/database/` | Schema, loading script and requirements |
| `backend/api/` | Flask API |
| `backend/algorithms/` | Hand-written ranking and clustering |
| `frontend/` | HTML, CSS and JavaScript dashboard |

## Database

SQLite. The schema is in [`backend/database/schema.sql`](backend/database/schema.sql).

| Table | Holds |
|---|---|
| `trips` | One row per clean trip |
| `vendors` | Taxi data providers; linked to `trips` and `excluded_trips` |
| `hours` | Each hour and its time of day; linked to `trips` |
| `excluded_trips` | Rows rejected by cleaning, with the reason |

## API

| Address | Returns |
|---|---|
| `/api/summary` | Totals and averages |
| `/api/trips` | Filtered, sorted pages of trips |
| `/api/trips/<id>` | One trip |
| `/api/hourly`, `/api/weekday`, `/api/heatmap` | Trips by time |
| `/api/durations` | Trips by length |
| `/api/top-zones` | Busiest pickup or drop-off areas |
| `/api/clusters` | Pickup hotspots |
| `/api/data-quality` | Counts of rows kept and removed |
| `/api/excluded` | The removed rows, by reason |

## Algorithms

- [`top_zones.py`](backend/algorithms/top_zones.py): counts pickups per 500 m square with a hand-written hash table, then ranks the squares with a hand-written merge sort.
- [`clusters.py`](backend/algorithms/clusters.py): groups the squares into hotspots with k-means.

## Photo credits

- Logo: Michelle Young / Untapped New York
