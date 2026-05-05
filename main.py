import tkinter as tk
from ui import FridgeToRecipe

def main():
    root = tk.Tk()
    app = FridgeToRecipe(root)
    root.mainloop()

if __name__ == "__main__":
    main()