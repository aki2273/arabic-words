# -*- coding: utf-8 -*-
import pandas as pd
import random
from deep_translator import GoogleTranslator

def load_arabic_dataset(csv_file_path):
    """
    Loads the Arabic words from the CSV file into a pandas DataFrame.
    The 'unique_arabic_words_list.csv' file has only one column: the word itself.
    """
    df = pd.read_csv(csv_file_path, header=None, names=['word'])
    return df

def filter_words_by_letters(df, known_letters):
    """
    Given a DataFrame with a column 'word' containing Arabic words,
    return only those words whose letters are all in known_letters.
    """
    filtered_list = []
    for w in df['word']:
        # Convert the word into a set of characters
        word_letters = set(w)
        
        # Check if the word's letters are a subset of known_letters
        if word_letters.issubset(known_letters):
            filtered_list.append(w)
    
    return filtered_list

def translate_arabic_words(words_list, max_results=10):
    """
    Takes a list of Arabic words and uses deep-translator's GoogleTranslator
    to translate them into English. 
    NOTE: Deep-translator does not provide a built-in 'pronunciation' field.
    
    We limit results to 'max_results' to avoid making too many translation calls.
    Returns a list of dictionaries with 'word' and 'english'.
    """
    translator = GoogleTranslator(source='ar', target='en')
    result = []
    
    # Randomly sample if we have more words than max_results
    if len(words_list) > max_results:
        words_list = random.sample(words_list, max_results)
    
    for arabic_word in words_list:
        english_meaning = translator.translate(arabic_word)
        
        # Placeholder for pronunciation (transliteration) - not provided by deep-translator
        # If you want real transliteration, you need a separate API or custom function.
        pronunciation = "N/A (deep-translator does not provide transliteration)"
        
        result.append({
            "word": arabic_word,
            "english": english_meaning,
            "pronunciation": pronunciation
        })
    
    return result

def main():
    # 1. Load the CSV dataset (download from GitHub and place locally)
    csv_path = "unique_arabic_words_list.csv"  # Update this path if necessary
    df_arabic = load_arabic_dataset(csv_path)
    
    print("Enter the Arabic letters you know (spaces optional).")
    print("Example: If you know ك,ت,ا,ب, you could type: كتاب or ك ت ا ب")
    
    user_input = input("> ").strip()
    
    # 2. Convert user input to a set of known letters
    if " " in user_input:
        known_letters = set(user_input.split())
    else:
        known_letters = set(user_input)
    
    # 3. Filter the big dataset to only words that use the known letters
    filtered_words = filter_words_by_letters(df_arabic, known_letters)
    
    if not filtered_words:
        print("\nNo words found that use only those letters.")
        return
    
    # 4. Translate a subset of these words into English
    #    (limit to 10 by default to avoid too many API calls)
    translated_results = translate_arabic_words(filtered_words, max_results=10)
    
    # 5. Display results
    print(f"\nFound {len(filtered_words)} matching words. Showing up to 10 random examples:\n")
    for item in translated_results:
        print(f"  - Arabic: {item['word']}")
        print(f"    English meaning: {item['english']}")
        print(f"    Pronunciation: {item['pronunciation']}")
        print("")

if __name__ == "__main__":
    main()
