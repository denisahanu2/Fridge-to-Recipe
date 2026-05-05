import tkinter as tk
from tkinter import messagebox, ttk
from turtledemo.sorting_animate import instructions1
from typing import Dict, List, Optional, Set
import requests
from api_client import TheMealDBClient
from matcher import RecipeMatcher
from models import Recipe, RecipeMatch
from storage import FavoriteManager, RecipeCache

class FridgeToRecipe:
    # main graphic interface
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Fridge to Recipe")
        self.root.geometry("1050x650")
        self.root.minsize(950, 560)

        self.api_client = TheMealDBClient()
        self.cache = RecipeCache()
        self.favorite_manager = FavoriteManager()

        self.current_matches: List[RecipeMatch] = []

        self.build_ui()
        self.set_status(f"Ready. Recipes saved locally: {len(self.cache.all_recipes())}")

    def build_ui(self):
        title = tk.Label(
            self.root,
            text="Fridge to Recipe",
            font=("Arial", 24, "bold"),
            pady=10
        )
        title.pack()

        subtitle = tk.Label(
            self.root,
            text="Enter the ingredients you have and get recipe recommendations.",
            font=("Arial", 11)
        )
        subtitle.pack()

        input_frame = tk.Frame(self.root, padx=20, pady=12)
        input_frame.pack(fill="x")

        tk.Label(
            input_frame,
            text="Available ingredients",
            font=("Arial", 11, "bold")
        ).pack(anchor="w")

        self.ingredients_entry = tk.Entry(input_frame, font=("Arial", 12))
        self.ingredients_entry.pack(fill="x", pady=5)
        self.ingredients_entry.insert(0, "chicken, rice, tomato")

        controls = tk.Frame(input_frame)
        controls.pack(fill="x", pady=8)

        tk.Label(controls, text="Minimum score:").pack(side="left")

        self.min_score_var = tk.StringVar(value="20")

        ttk.Combobox(
           controls,
            textvariable=self.min_score_var,
            values=["0", "10", "20", "30", "50", "75"],
            width=6,
            state="readonly"
        ).pack(side="left", padx=5)

        tk.Button(
            controls,
            text="Search online and save",
            command=self.search_online
        ).pack(side="left", padx=5)

        tk.Button(
            controls,
            text="Search in cache",
            command=self.search_cache
        ).pack(side="left", padx=5)

        tk.Button(
            controls,
            text="Random online recipe",
            command=self.fetch_random_recipe,
        ).pack(side="left", padx=5)

        tk.Button(
            controls,
            text="Favorites",
            command=self.show_favorites,
        ).pack(side="left", padx=5)

        tk.Button(
            controls,
            text="Cache statistics",
            command=self.show_cache_statistics,
        ).pack(side="left", padx=5)

        main_frame = tk.Frame(self.root, padx=20, pady=10)
        main_frame.pack(fill="both", expand=True)

        columns = ("name", "category", "area", "score", "missing", "count")

        self.table = ttk.Treeview(
            main_frame,
            columns=columns,
            show="headings",
            height=13
        )

        self.table.heading("name", text="Recipe")
        self.table.heading("category", text="Category")
        self.table.heading("area", text="Area")
        self.table.heading("score", text="Score")
        self.table.heading("missing", text="Missing ingredients")
        self.table.heading("count", text="Nb. ingredients")

        self.table.column("name", width=210)
        self.table.column("category", width=100)
        self.table.column("area", width=100)
        self.table.column("score", width=80)
        self.table.column("missing", width=360)
        self.table.column("count", width=70)

        self.table.pack(side="left", fill="both", expand=True)
        self.table.bind("<Double-1>", self.show_selected_details)

        scrollbar = ttk.Scrollbar(
            main_frame,
            orient="vertical",
            command=self.table.yview
        )

        self.table.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        bottom = tk.Frame(self.root, padx=20, pady=10)
        bottom.pack(fill="x")

        tk.Button(
            bottom,
            text="Recipe details",
            command=self.show_selected_details
        ).pack(side="left")

        tk.Button(
            bottom,
            text="Add to favorites",
            command=self.add_selected_to_favorites
        ).pack(side="left", padx=8)

        tk.Button(
            bottom,
            text="Clear cache",
            command=self.clear_cache
        ).pack(side="left", padx=8)

        self.status_label = tk.Label(bottom, text="", anchor="w")
        self.status_label.pack(side="left", padx=15)

    @staticmethod
    def parse_ingredients(text: str) -> Set[str]:
        # transforms text into ingredients set
        return {ingredient.strip().lower() for ingredient in text.split(",") if ingredient.strip()}

    def search_online(self):
        available = self.parse_ingredients(self.ingredients_entry.get())

        if not available:
            messagebox.showwarning("Attention", "Enter at least one ingredient.")
            return

        self.set_status("Searching for recipes online...")
        self.root.update_idletasks()

        try:
            recipes = self.fetch_recipes_for_ingredients(available)

            if recipes:
                self.cache.add_many(recipes)
                self.set_status(f"I downloaded {len(recipes)} recipes. Total cache: {len(self.cache.all_recipes())}")
            else:
                self.set_status("I haven't found recipes online. Searching in local cache.")

        except requests.RequestException as error:
            messagebox.showwarning("Unavailable connection", f"I couldn't access the API. Using cache networks.\n\n{error}")

        self.show_matches_from_cache(available)

    def search_cache(self):
        available = self.parse_ingredients(self.ingredients_entry.get())

        if not available:
            messagebox.showwarning("Attention", "Enter at least one ingredient.")
            return

        self.show_matches_from_cache(available)

    def fetch_recipes_for_ingredients(self, ingredients: Set[str]) -> List[Recipe]:
        # searches online for every ingredient
        recipe_ids = set()

        for ingredient in ingredients:
            ids = self.api_client.filter_by_ingredient(ingredient)

            # we limit the nb so the application can respond faster
            recipe_ids.update(ids[:8])

        recipes = []

        for recipe_id in recipe_ids:
            cached = self.cache.get(recipe_id)

            if cached:
                recipes.append(cached)
                continue

            recipe = self.api_client.lookup_recipe(recipe_id)

            if recipe:
                recipes.append(recipe)

        return recipes

    def show_matches_from_cache(self, available: Set[str]):
        min_score = float(self.min_score_var.get())

        recipes = self.cache.all_recipes()

        self.current_matches = RecipeMatcher.match(recipes, available, min_score=min_score)

        self.refresh_table()

        self.set_status(f"Showing {len(self.current_matches)} matches from {len(recipes)} saved recipes.")

    def refresh_table(self):
        for row in self.table.get_children():
            self.table.delete(row)

        for index, match in enumerate(self.current_matches):
            missing_text = ", ".join(match.missing[:8])

            if len(match.missing) > 8:
                missing_text += " ..."

            if not missing_text:
                missing_text = "nothing"

            self.table.insert(
                "",
                "end",
                iid=str(index),
                values=(
                    match.recipe.name,
                    match.recipe.category,
                    match.recipe.area,
                    f"{match.score:.0f}%",
                    missing_text,
                    len(match.recipe.ingredients)
                )
            )

    def get_selected_match(self) -> Optional[RecipeMatch]:
        selected = self.table.selection()

        if not selected:
            return None

        index = int(selected[0])

        if index < 0 or index >= len(self.current_matches):
            return None

        return self.current_matches[index]

    def show_selected_details(self, event=None):
        selected = self.get_selected_match()

        if not selected:
            messagebox.showinfo("Info", "Select a recipe from table.")
            return

        recipe = selected.recipe

        ingredients = ", ".join(recipe.ingredients)
        missing = ", ".join(selected.missing) if selected.missing else "nothing"

        instructions = recipe.instructions[:1200]

        if len(recipe.instructions) > 1200:
            instructions += "..."

        text = (
            f"{recipe.name}\n\n"
            f"Category: {recipe.category}\n"
            f"Matching score: {selected.score:.0f}%\n\n"
            f"Ingredients:\n{ingredients}\n\n"
            f"Missing:\n{missing}\n\n"
            f"Instructions:\n{instructions}"
        )

        messagebox.showinfo("Recipe details", text)

    def add_selected_to_favorites(self):
        selected = self.get_selected_match()

        if not selected:
            messagebox.showinfo("Info", "Select a recipe from table.")
            return

        self.favorite_manager.add(selected.recipe)

        messagebox.showinfo("Success", f"'{selected.recipe.name}' was added to favorites.")

    def fetch_random_recipe(self):
        try:
            recipe = self.api_client.random_recipe()

            if not recipe:
                messagebox.showinfo("Info", "I couldn't download a random recipe.")
                return

            self.cache.add(recipe)

            messagebox.showinfo("Random recipe", str(recipe))
            self.set_status(f"Random recipe saved in cache: {recipe.name}")

        except requests.RequestException as error:
            messagebox.showwarning("Error", f"I couldn't access API.\n\n{error}")

    def show_favorites(self):
        favorites = self.favorite_manager.all_favorites()

        if not favorites:
            messagebox.showinfo("Favorites", "You don't have any favorite recipes.")
            return

        text = "Favorite recipes:\n\n"

        for index, recipe in enumerate(favorites, start=1):
            text += (f"{index}. {recipe['name']} - {recipe['category']} - {recipe.get('saved_at', '')}")

        messagebox.showinfo("Favorite", text)

    def show_cache_statistics(self):
        recipes = self.cache.all_recipes()

        if not recipes:
            messagebox.showinfo("Statistics", "Cache is empty.")
            return

        categories: Dict[str, int] = {}
        areas: Dict[str, int] = {}

        for recipe in recipes:
            categories[recipe.category] = categories.get(recipe.category, 0) + 1
            areas[recipe.area] = areas.get(recipe.area, 0) + 1

        top_categories = sorted(categories.items(), key=lambda item: item[1], reverse=True)[:5]

        top_areas = sorted(areas.items(), key=lambda  item: item[1], reverse=True)[:5]

        text = f"Recipes saved in cache: {len(recipes)}\n\n"

        text += "Top categories:\n"
        for category, count in top_categories:
            text += f"- {category}: {count}\n"

        text += "Top culinary areas:\n"
        for area, count in top_areas:
            text += f"- {area}: {count}\n"

        messagebox.showinfo("Cache statistics", text)

    def clear_cache(self):
        confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete all recipes saved in cache?")

        if confirm:
            self.cache.clear()
            self.current_matches = []
            self.refresh_table()
            self.set_status("Cache has been cleared.")

    def set_status(self, text: str):
        self.status_label.config(text=text)