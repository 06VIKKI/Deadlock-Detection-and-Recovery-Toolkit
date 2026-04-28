import tkinter as tk
from tkinter import ttk
from deadlock_simulator.tabs.rag_tab import RAGTab

class App:
    def __init__(self, root):
        notebook = ttk.Notebook(root)
        notebook.pack(fill="both", expand=True)

        rag = RAGTab(notebook)
        notebook.add(rag.frame, text="RAG Simulator")