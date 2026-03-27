import json
import tkinter as tk
from tkinter import ttk, messagebox
import ctypes
import platform
import sv_ttk
import pywinstyles, sys


def apply_theme_to_titlebar(root):
    version = sys.getwindowsversion()

    if version.major == 11 and version.build >= 22000:
        # Set the title bar color to the background color on Windows 11 for better appearance
        pywinstyles.change_header_color(root, "#1c1c1c" if sv_ttk.get_theme() == "dark" else "#fafafa")
    elif version.major == 10:
        pywinstyles.apply_style(root, "dark" if sv_ttk.get_theme() == "dark" else "normal")

        # A hacky way to update the title bar's color on Windows 10 (it doesn't update instantly like on Windows 11)
        root.wm_attributes("-alpha", 0.99)
        root.wm_attributes("-alpha", 1)


if platform.system() == "Windows":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)  # Make the app DPI-aware
    except Exception:
        pass

# Load the JSON data
with open('translated.json', 'r', encoding='utf-8') as file:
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

# Function to filter words based on selected letters
def filter_words():
    selected_letters = [letter for letter, btn in letter_buttons.items() if btn['relief'] == tk.SUNKEN]

    if not selected_letters:
        messagebox.showwarning("Selection Error", "Please select at least one letter.")
        return

    filtered_words = []
    selected_letters_set = set(selected_letters)

    for main_letter, lengths in arabic_words_data.items():
        for word_list in lengths.values():
            for word_entry in word_list:
                arabic_word = word_entry['arabic_word']
                word_set = set(arabic_word)

                # Include words based on the selected filter mode
                if filter_mode.get() == "subset":
                    # Words containing only the selected letters (any subset)
                    if word_set.issubset(selected_letters_set):
                        filtered_words.append((arabic_word, word_entry['english_translation'], word_entry['phonetic_pronunciation']))
                elif filter_mode.get() == "all":
                    # Words containing exactly all selected letters and no additional letters
                    if word_set == selected_letters_set:
                        filtered_words.append((arabic_word, word_entry['english_translation'], word_entry['phonetic_pronunciation']))

    display_results(filtered_words)

# Function to display results
def display_results(words):
    for row in results_tree.get_children():
        results_tree.delete(row)

    for word in words:
        results_tree.insert("", "end", values=word)

# Toggle button selection state
def toggle_button(button, letter):
    if button['relief'] == tk.RAISED:
        button['relief'] = tk.SUNKEN
        button['bg'] = "#3f3f46"
        button['fg'] = "#f4f4f5"
    else:
        button['relief'] = tk.RAISED
        button['bg'] = "#27272a"
        button['fg'] = "#f4f4f5"

# Create GUI window
root = tk.Tk()
root.title("Arabic Word Filter")
root.geometry("1920x1600")
root.configure(bg="#18181b")


# Example usage (replace `root` with the reference to your main/Toplevel window)
sv_ttk.set_theme("dark")
apply_theme_to_titlebar(root)




# Frame for letter buttons
letters_frame = tk.Frame(root, bg="#18181b")
letters_frame.pack(side=tk.TOP, pady=10)

letter_buttons = {}
row = 0
col = 0

# Assign Arabic letters and their translations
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
    if col > 7:  # Adjust columns per row
        col = 0
        row += 1

# Frame for filter mode
filter_frame = tk.Frame(root, bg="#18181b")
filter_frame.pack(side=tk.TOP, pady=10)

filter_mode = tk.StringVar(value="subset")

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
style = ttk.Style()
style.theme_use('default')
style.configure("Treeview.Heading", font=("Helvetica", 16), background="#3f3f46", foreground="#f4f4f5")
style.configure("Treeview", font=("Helvetica", 15), rowheight=35, fieldbackground="#18181b", background="#18181b", foreground="#f4f4f5")
style.map("Treeview.Heading", background=[("selected", "#18181b")], foreground=[("selected", "#18181b")])
for col in columns:
    results_tree.heading(col, text=col)
    results_tree.column(col, width=200, anchor=tk.CENTER)
results_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)



root.mainloop()