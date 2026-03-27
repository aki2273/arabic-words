import json
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import ctypes
import platform
import sv_ttk
import pywinstyles, sys

# Function to apply Windows titlebar theme
def apply_theme_to_titlebar(root):
    version = sys.getwindowsversion()

    if version.major == 11 and version.build >= 22000:
        pywinstyles.change_header_color(root, "#1c1c1c" if sv_ttk.get_theme() == "dark" else "#fafafa")
    elif version.major == 10:
        pywinstyles.apply_style(root, "dark" if sv_ttk.get_theme() == "dark" else "normal")
        root.wm_attributes("-alpha", 0.99)
        root.wm_attributes("-alpha", 1)

# Make the app DPI-aware on Windows
if platform.system() == "Windows":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass

# Load JSON data
json_file_path = 'translated.json'
with open(json_file_path, 'r', encoding='utf-8') as file:
    arabic_words_data = json.load(file)

# Arabic letters and their translations
arabic_letters = [
    ("ا", "Alif"), ("ب", "Ba"), ("ت", "Ta"), ("ث", "Tha"),
    ("ج", "Jim"), ("ح", "Ha"), ("خ", "Kha"), ("د", "Dal"),
    ("ذ", "Dhal"), ("ر", "Ra"), ("ز", "Zay"), ("س", "Sin"),
    ("ش", "Shin"), ("ص", "Sad"), ("ض", "Dad"), ("ط", "Ta"),
    ("ظ", "Zha"), ("ع", "Ain"), ("غ", "Ghain"), ("ف", "Fa"),
    ("ق", "Qaf"), ("ك", "Kaf"), ("ل", "Lam"), ("م", "Mim"),
    ("ن", "Nun"), ("ه", "Ha"), ("و", "Waw"), ("ي", "Ya")
]

# Create GUI window **before** using tk.StringVar()
root = tk.Tk()
root.title("Arabic Word Filter")
root.geometry("1920x1600")
root.configure(bg="#18181b")

# Now we can safely initialize tk.StringVar()
filter_mode = tk.StringVar(value="subset")
letter_buttons = {}

sv_ttk.set_theme("dark")
apply_theme_to_titlebar(root)

# Frame for letter buttons
letters_frame = tk.Frame(root, bg="#18181b")
letters_frame.pack(side=tk.TOP, pady=10)

row, col = 0, 0
for arabic_letter, english_translation in arabic_letters:
    btn = tk.Button(
        letters_frame,
        text=f"{arabic_letter}\n{english_translation}",
        width=12,
        height=3,
        relief=tk.RAISED,
        bg="#27272a",
        fg="#f4f4f5",
        activebackground="#3f3f46",
        activeforeground="#f4f4f5",
        font=("Arial", 15),
        command=lambda b=arabic_letter: toggle_button(letter_buttons[b], b),
    )
    btn.grid(row=row, column=col, padx=10, pady=10)
    letter_buttons[arabic_letter] = btn

    col += 1
    if col > 7:
        col = 0
        row += 1

# Frame for filter mode
filter_frame = tk.Frame(root, bg="#18181b")
filter_frame.pack(side=tk.TOP, pady=10)

subset_radio = tk.Radiobutton(
    filter_frame,
    text="Words Containing Subset of Selected Letters",
    variable=filter_mode,
    value="subset",
    bg="#18181b",
    fg="#f4f4f5",
    activebackground="#3f3f46",
    activeforeground="#f4f4f5",
    selectcolor="#3f3f46",
    font=("Helvetica", 12)
)
subset_radio.pack(side=tk.LEFT, padx=10)

all_radio = tk.Radiobutton(
    filter_frame,
    text="Words Containing All Selected Letters",
    variable=filter_mode,
    value="all",
    bg="#18181b",
    fg="#f4f4f5",
    activebackground="#3f3f46",
    activeforeground="#f4f4f5",
    selectcolor="#3f3f46",
    font=("Helvetica", 12)
)
all_radio.pack(side=tk.LEFT, padx=10)

# Button to filter words
filter_button = tk.Button(
    root,
    text="Filter Words",
    command=filter_words,
    bg="#3f3f46",
    fg="#f4f4f5",
    activebackground="#3f3f46",
    activeforeground="#f4f4f5",
    font=("Helvetica", 14),
    relief=tk.RAISED,
    width=20,
    height=2,
)
filter_button.pack(pady=15)

# Treeview to display results
columns = ("Arabic Word", "Translation", "Pronunciation")
results_tree = ttk.Treeview(root, columns=columns, show="headings")

for col in columns:
    results_tree.heading(col, text=col)
    results_tree.column(col, width=200, anchor=tk.CENTER)

results_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

# Bind double-click event to edit translation
results_tree.bind("<Double-1>", edit_translation)

root.mainloop()
