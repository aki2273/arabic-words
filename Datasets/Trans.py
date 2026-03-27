import json
import os
from googletrans import Translator

def load_json(file_path):
    """
    Loads a JSON file and returns the dictionary.
    If the file doesn't exist or can't be read, returns an empty dictionary.
    """
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return {}
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def translate_arabic_words(data, translator):
    """
    Given a dictionary `data` of the form:
       {
         "alf": {
            "2": [...list of words...],
            "3": [...list of words...]
         },
         "anotherKey": { ... }
         ...
       }
    This function translates each Arabic word into English using `googletrans`
    and returns a new dictionary with translations.
    """
    translated_data = {}
    
    for main_key, nested_dict in data.items():
        # main_key could be e.g. 'alf'
        # nested_dict could be {"2": [...], "3": [...]}
        translated_data[main_key] = {}
        
        for length_key, words_list in nested_dict.items():
            # length_key e.g. '2', '3'
            # words_list is a list of Arabic words
            translations_for_this_key = []
            
            for word in words_list:
                try:
                    result = translator.translate(word, src='ar', dest='en')
                    # If you want the English translation:
                    english_translation = result.text
                    # If you want transliteration (how it's pronounced):
                    # transliteration = result.pronunciation  # Sometimes not always accurate

                    translations_for_this_key.append({
                        "word_ar": word,
                        "translation_en": english_translation,
                        # "transliteration": transliteration
                    })
                except Exception as e:
                    print(f"Error translating word '{word}': {e}")
                    translations_for_this_key.append({
                        "word_ar": word,
                        "translation_en": None
                    })
            
            translated_data[main_key][length_key] = translations_for_this_key
    
    return translated_data

def main():
    # 1. Instantiate the translator
    translator = Translator()

    # 2. Load all JSON data
    endsWithWords       = load_json('endsWithWords.json')
    endsWithWordsSome   = load_json('endsWithWordsSome.json')
    startWithWords      = load_json('startWithWords.json')
    startWithWordSome   = load_json('startWithWordSome.json')

    # 3. Translate data from each JSON
    endsWithWords_translated     = translate_arabic_words(endsWithWords, translator)
    endsWithWordsSome_translated = translate_arabic_words(endsWithWordsSome, translator)
    startWithWords_translated    = translate_arabic_words(startWithWords, translator)
    startWithWordSome_translated = translate_arabic_words(startWithWordSome, translator)

    # 4. (Optional) Save the translated results back into JSON
    with open('endsWithWords_translated.json', 'w', encoding='utf-8') as f:
        json.dump(endsWithWords_translated, f, ensure_ascii=False, indent=2)
    
    with open('endsWithWordsSome_translated.json', 'w', encoding='utf-8') as f:
        json.dump(endsWithWordsSome_translated, f, ensure_ascii=False, indent=2)

    with open('startWithWords_translated.json', 'w', encoding='utf-8') as f:
        json.dump(startWithWords_translated, f, ensure_ascii=False, indent=2)

    with open('startWithWordSome_translated.json', 'w', encoding='utf-8') as f:
        json.dump(startWithWordSome_translated, f, ensure_ascii=False, indent=2)

    # 5. Print some sample outputs (optional)
    print("Sample translations from endsWithWords:")
    for main_key, nested in endsWithWords_translated.items():
        for length_key, translations_list in nested.items():
            for item in translations_list[:3]:  # show only first 3 for brevity
                print(f"Arabic: {item['word_ar']} -> English: {item['translation_en']}")
            print("---")
        print("===")

if __name__ == "__main__":
    main()
