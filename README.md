# Fridge to Recipe — Hybrid Recipe Finder

## Description

Fridge to Recipe is a Python desktop application that recommends recipes based on the ingredients the user already has.

The app uses an online recipe API, saves recipes locally, and can also work with cached data.

## Features

The application can:

* search recipes by available ingredients;
* fetch recipes from TheMealDB API;
* save recipes locally in a JSON cache;
* search recipes from local cache;
* calculate a recipe match score;
* display missing ingredients;
* show recipe details;
* save favorite recipes;
* display cache statistics;
* clear local cache.

## Technologies Used

* Python
* Tkinter
* Requests
* JSON
* TheMealDB API

## Project Structure

```text
fridge-to-recipe/
│
├── main.py
├── models.py
├── api_client.py
├── storage.py
├── matcher.py
├── ui.py
├── requirements.txt
│
├── data/
│   ├── cache_recipes.json
│   └── favorites.json
│
└── README.md
```

## Installation

Install the required dependency:

```bash
pip install -r requirements.txt
```

The `requirements.txt` file contains:

```text
requests
```

## How to Run

Run the application with:

```bash
python main.py
```

## How to Use

Enter ingredients separated by commas, for example:

```text
chicken, rice, tomato
```

Then choose a minimum match score and click **Search online and save**.

The app will search recipes online, save them locally, and display matching recipes in the table.

You can select a recipe and click **Recipe details** to see more information.

You can also click **Add to favorites** to save a recipe as a favorite.

## Match Score

The match score shows how well a recipe fits the ingredients entered by the user.

```text
score = matched ingredients / total recipe ingredients * 100
```

Example:

```text
User ingredients:
chicken, rice, tomato

Recipe ingredients:
chicken, rice, salt, pepper, ginger

Score:
2 / 5 * 100 = 40%
```

## Hybrid Mode

The app works in two modes.

### Online Mode

Recipes are fetched from TheMealDB API.

### Local Mode

Downloaded recipes are saved in `data/cache_recipes.json` and can be used later without searching online again.

## Example Inputs

```text
chicken, rice, tomato
```

```text
egg, milk, flour
```

```text
beef, onion, potato
```

```text
apple, sugar, flour
```

## Notes

Ingredients should be written in English.

If no recipes appear, lower the minimum score to `0` or `10`.

The app stores favorite recipes in:

```text
data/favorites.json
```

The app stores cached recipes in:

```text
data/cache_recipes.json
```

## Possible Improvements

The project could be improved by adding:

* Romanian to English ingredient translation;
* better ingredient matching;
* recipe images;
* filters by category or cuisine;
* manual recipe creation;
* a more advanced user interface.

## Conclusion

Fridge to Recipe is a practical Python project that combines object-oriented programming, file handling, API usage, JSON storage, and a graphical user interface.
