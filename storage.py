import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from models import Recipe

class RecipeCache:
    # manages local recipe cache
    def __init__(self, file_path: str = "data/cache_recipes.json"):
        self.file_path = file_path
        self.recipes: Dict[str, Recipe] = {}
        self.load()

    def load(self):
        # loads locally saved recipes
        if not os.path.exists(self.file_path):
            self.recipes = {}
            return

        try:
            with open(self.file_path, "r", encoding="utf-8") as file:
                data = json.load(file)

            self.recipes = {item["recipe_id"]: Recipe.from_dict(item) for item in data if item.get("recipe_id")}

        except (json.JSONDecodeError, KeyError):
            self.recipes = {}

    def save(self):
        # saves recipes in json file
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)

        with open(self.file_path, "w", encoding="utf-8") as file:
            json.dump(
                [recipe.to_dict() for recipe in self.recipes.values()],
                file,
                indent=4,
                ensure_ascii=False
            )

    def add(self, recipe: Recipe):
        self.recipes[recipe.recipe_id] = recipe
        self.save()

    def add_many(self, recipes: List[Recipe]):
        for recipe in recipes:
            self.recipes[recipe.recipe_id] = recipe
        self.save()

    def get(self, recipe_id: str) -> Optional[Recipe]:
        return self.recipes.get(recipe_id)

    def all_recipes(self) -> List[Recipe]:
        return list(self.recipes.values())

    def clear(self):
        self.recipes = {}
        self.save()

class FavoriteManager:
    # manages favorite recipes
    def __init__(self, file_path: str = "data/favorites.json"):
        self.file_path = file_path
        self.favorites: Dict[str, Dict] = {}
        self.load()

    def load(self):
        if not os.path.exists(self.file_path):
            self.favorites = {}
            return

        try:
            with open(self.file_path, "r", encoding="utf-8") as file:
                data = json.load(file)

            self.favorites = {item["recipe_id"]: item for item in data if item.get("recipe_id")}

        except (json.JSONDecodeError, KeyError):
            self.favorites = {}

    def save(self):
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)

        with open(self.file_path, "w", encoding="utf-8") as file:
            json.dump(
                list(self.favorites.values()),
                file,
                indent=4,
                ensure_ascii=False
            )

    def add(self, recipe: Recipe):
        data = recipe.to_dict()
        data["saved_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.favorites[recipe.recipe_id] = data
        self.save()

    def all_favorites(self) -> List[Dict]:
        return list(self.favorites.values())