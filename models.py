from dataclasses import dataclass
from typing import Dict, List, Set

@dataclass
class Recipe:
    # base class for a recipe
    recipe_id: str
    name: str
    category: str
    area: str
    instructions: str
    ingredients: List[str]
    image_url: str = ""
    source_url: str = ""

    def match_score(self, available_ingredients: Set[str]) -> float:
        # calculates matching percentage between user's ingredients and recipe's ingredients
        if not self.ingredients:
            return 0.0

        matched = [ingredient for ingredient in self.ingredients if ingredient.lower() in available_ingredients]

        return len(matched) / len(self.ingredients) * 100

    def missing_ingredients(self, available_ingredients: Set[str]) -> List[str]:
        # returns missing ingredients list
        return [ingredient for ingredient in self.ingredients if ingredient.lower() not in available_ingredients]

    def to_dict(self) -> Dict:
        # transforms object into dict
        return {
            "recipe_id": self.recipe_id,
            "name": self.name,
            "category": self.category,
            "area": self.area,
            "instructions": self.instructions,
            "ingredients": self.ingredients,
            "image_url": self.image_url,
            "source_url": self.source_url
        }

    @classmethod
    def from_dict(cls, data: Dict):
        # creates a Recipe object from dict
        return cls(
            recipe_id=str(data.get("recipe_id", "")),
            name=data.get("name", "Unknown recipe"),
            category=data.get("category", "Unknown"),
            area=data.get("area", "Unknown"),
            instructions=data.get("instructions", ""),
            ingredients=data.get("ingredients", []),
            image_url=data.get("image_url", ""),
            source_url=data.get("source_url", "")
        )

    def __str__(self):
        return f"{self.name} | {self.category} | {self.area}"

    def __lt__(self, other):
        return self.name < other.name


class VegeterianRecipe(Recipe):
    def __str__(self):
        return "[Vegeterian] " + super().__str__()

@dataclass
class RecipeMatch:
    recipe: Recipe
    score: float
    missing: List[str]