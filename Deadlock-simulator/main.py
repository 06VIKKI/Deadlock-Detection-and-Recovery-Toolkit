import tkinter as tk
from app import App

root = tk.Tk()
root.title("Deadlock Simulator")
root.geometry("1000x600")

App(root)

root.mainloop()