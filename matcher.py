from typing import List, Set
from models import Recipe, RecipeMatch

class RecipeMatcher:
    # calculates matches between available ingredients and recipes

    @staticmethod
    def match(recipes: List[Recipe], available_ingredients: Set[str], min_score: float = 0) -> List[RecipeMatch]:
        matches = []

        for recipe in recipes:
            score = recipe.match_score(available_ingredients)
            missing = recipe.missing_ingredients(available_ingredients)

            if score >= min_score:
                matches.append(RecipeMatch(recipe=recipe, score=score, missing=missing))

        return sorted(matches, key=lambda match: (-match.score, len(match.missing), match.recipe.name))