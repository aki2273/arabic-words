import json
from transformers import MarianMTModel, MarianTokenizer
from camel_tools.utils.transliterate import Transliterator
from camel_tools.utils.charmap import CharMapper
import torch
from tqdm import tqdm

# Load the input JSON file
input_file = "jsonformatter.txt"
output_file = "translated_wordssa.json"

# Initialize the MarianMT model and tokenizer for Arabic-to-English
model_name = "Helsinki-NLP/opus-mt-ar-en"
tokenizer = MarianTokenizer.from_pretrained(model_name)
model = MarianMTModel.from_pretrained(model_name).to("cuda" if torch.cuda.is_available() else "cpu")

# Initialize the transliterator with Safe Buckwalter
ar2safebw_mapper = CharMapper.builtin_mapper('ar2safebw')
transliterator = Transliterator(ar2safebw_mapper)

def translate_arabic_to_english(texts):
    """
    Translate a batch of Arabic texts to English using a MarianMT model.
    """
    device = "cuda" if torch.cuda.is_available() else "cpu"
    inputs = tokenizer(texts, return_tensors="pt", padding=True, truncation=True).to(device)
    translated = model.generate(**inputs)
    return [tokenizer.decode(t, skip_special_tokens=True) for t in translated]

def is_valid_arabic(word):
    """
    Validate if the word contains valid Arabic characters.
    """
    return all('؀' <= char <= 'ۿ' for char in word)

def process_words(words):
    """
    Process a list of Arabic words to include their translations and transliterations.
    """
    valid_words = [word for word in words if is_valid_arabic(word)]
    translations = translate_arabic_to_english(valid_words)
    transliterations = [transliterator.transliterate(word) for word in valid_words]
    return [
        {
            'arabic_word': word,
            'english_translation': translation,
            'phonetic_pronunciation': transliteration
        }
        for word, translation, transliteration in zip(valid_words, translations, transliterations)
    ]

# Read the input file
with open(input_file, 'r', encoding='utf-8') as file:
    data = json.load(file)

# Process the words with a progress bar
translated_data = {}
for key, value in tqdm(data.items(), desc="Processing groups", unit="group"):
    if isinstance(value, dict):
        translated_data[key] = {}
        for sub_key, words in tqdm(value.items(), desc=f"Processing {key}", unit="subgroup", leave=False):
            translated_data[key][sub_key] = process_words(words)

# Save the translated and transliterated data to a new JSON file
with open(output_file, 'w', encoding='utf-8') as file:
    json.dump(translated_data, file, ensure_ascii=False, indent=4)

print(f"Translated and transliterated data has been saved to {output_file}.")
