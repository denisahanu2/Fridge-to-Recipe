import requests
from typing import Dict, List, Optional
from models import Recipe, VegeterianRecipe

class TheMealDBClient:
    # client for TheMealDB API
    BASE_URL = "https://www.themealdb.com/api/json/v1/1"

    def __init__(self, timeout: int = 10):
        self.timeout = timeout

    def filter_by_ingredient(self, ingredient: str) -> List[str]:
        # searches recipes starting from one ingredient
        # return list of recipes id's
        url = f"{self.BASE_URL}/filter.php"
        params = {"i": ingredient.replace(" ", "_")}

        response = requests.get(url, params=params, timeout=self.timeout)
        response.raise_for_status()

        data = response.json()
        meals = data.get("meals") or []

        return [meal["idMeal"] for meal in meals if "idMeal" in meal]

    def lookup_recipe(self, recipe_id: str) -> Optional[Recipe]:
        # downloads full recipe details
        url = f"{self.BASE_URL}/lookup.php"
        params = {"i": recipe_id}

        response = requests.get(url, params=params, timeout=self.timeout)
        response.raise_for_status()

        data = response.json()
        meals = data.get("meals") or []

        if not meals:
            return None

        return self._parse_meal(meals[0])

    def random_recipe(self) -> Optional[Recipe]:
        # downloads a random recipe
        url = f"{self.BASE_URL}/random.php"

        response = requests.get(url, timeout=self.timeout)
        response.raise_for_status()

        data = response.json()
        meals = data.get("meals") or []

        if not meals:
            return None

        return self._parse_meal(meals[0])

    @staticmethod
    def _parse_meal(meal: Dict) -> Recipe:
        # transforms API response into Recipe object
        ingredients = []

        for i in range(1, 21):
            ingredient = meal.get(f"strIngredient{i}")

            if ingredient and ingredient.strip():
                ingredients.append(ingredient.strip().lower())

        recipe = Recipe(
            recipe_id=str(meal.get("idMeal", "")),
            name=meal.get("strMeal", "Unknown recipe"),
            category=meal.get("strCategory", "Unknown"),
            area=meal.get("strArea", "Unknown"),
            instructions=meal.get("strInstructions", ""),
            ingredients=ingredients,
            image_url=meal.get("strMealThumb", ""),
            source_url=meal.get("strSource", "")
        )

        if recipe.category.lower() in ["vegeterian", "vegan"]:
            return VegeterianRecipe(**recipe.to_dict())

        return recipe