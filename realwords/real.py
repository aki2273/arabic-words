import json
import os
import requests
from tqdm import tqdm

file_path = "translated.json"
filtered_file_path = "filtered.json"


def validate_batch_of_translations(english_texts):
    """
    Query a local Ollama instance for multiple translations at once.
    Expects a single response with 'yes' or 'no' per line, in order.
    Make sure Ollama is running on port 11434.
    
    Returns a list of booleans, where True => meaningful, False => not meaningful.
    The length of the returned list matches the length of english_texts.
    """
    try:
        # 1. Construct the multiline prompt
        #    e.g. "Are the following English translations real words?\n1) love\n2) cat\n ...\n Answer 'yes' or 'no' per line in order."
        #    We’ll keep it simple; just list the translations.
        prompt_lines = [
            "Are the following English translations real words? For each translation, answer 'yes' or 'no' on a new line in the same order:",
        ]
        for idx, text in enumerate(english_texts, start=1):
            prompt_lines.append(f"{idx}) {text}")

        prompt = "\n".join(prompt_lines)

        # 2. Send request to Ollama
        url = "http://localhost:11434/api/generate"
        payload = {
            "model": "qwen2.5:32b-instruct",  # Update to your installed model name
            "prompt": prompt,
            "stream": False,
        }
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()

        result = response.json()
        # Ollama's JSON result typically has "response" key with the text
        # containing the model's entire answer. We'll split by lines and parse.
        raw_answer = result.get("response", "").strip()

        # 3. Parse the line-by-line answers
        answers = [line.strip().lower() for line in raw_answer.splitlines() if line.strip()]

        # 4. Because the model might add extra text, we only care about as many lines
        #    as we have translations (or we do an alignment check).
        #    We'll interpret a line that has "yes" as True, and "no" as False.
        validated = []
        for ans in answers[: len(english_texts)]:
            if "yes" in ans:
                validated.append(True)
            elif "no" in ans:
                validated.append(False)
            else:
                # If the answer is ambiguous, default to False or handle as needed
                validated.append(False)

        # If we didn't get enough lines, pad with False
        while len(validated) < len(english_texts):
            validated.append(False)

        return validated

    except requests.exceptions.RequestException as e:
        print(f"[Ollama] Error fetching translation batch: {e}")
        # On error, default all to False
        return [False] * len(english_texts)


# 1. Load the original data
with open(file_path, "r", encoding="utf-8") as f:
    data = json.load(f)

# 2. Try to load partial results from filtered_file_path (resuming logic)
if os.path.exists(filtered_file_path):
    with open(filtered_file_path, "r", encoding="utf-8") as f:
        filtered_data = json.load(f)
    print(f"[INFO] Loaded existing partial results from {filtered_file_path}")
else:
    filtered_data = {}

# 3. Ensure filtered_data has the correct structure
for category, levels in data.items():
    if category not in filtered_data:
        filtered_data[category] = {}
    for level in levels:
        if level not in filtered_data[category]:
            filtered_data[category][level] = []

# 4. Calculate total words in the original data (for the progress bar)
total_words = sum(len(words) for levels in data.values() for words in levels.values())

# 5. Count how many words have already been processed
already_processed = 0
for category, levels in filtered_data.items():
    for level, words in levels.items():
        already_processed += len(words)

# Create the progress bar
with tqdm(total=total_words, desc="Filtering Translations", ncols=80) as pbar:
    # If we already processed some words, move the bar forward
    pbar.update(already_processed)

    # 6. Main processing loop
    for category, levels in data.items():
        for level, words in levels.items():

            # Convert existing translations in filtered_data to a set for quick lookup
            existing_translations = {
                item["english_translation"] for item in filtered_data[category][level]
            }

            # We'll accumulate a batch of up to 10 words before querying
            batch = []
            batch_indices = []  # to keep track of which index from "words" each belongs to

            for i, word in enumerate(words):
                english_text = word["english_translation"]
                
                # Skip if we already validated this english_text
                if english_text in existing_translations:
                    continue

                # Accumulate in the batch
                batch.append(english_text)
                batch_indices.append(i)

                # If we have 10 items, validate them
                if len(batch) == 10:
                    results = validate_batch_of_translations(batch)
                    for (idx_in_batch, result) in enumerate(results):
                        if result:  # "yes"
                            # Keep that word in filtered data
                            original_index = batch_indices[idx_in_batch]
                            w = words[original_index]
                            filtered_data[category][level].append(w)
                            existing_translations.add(w["english_translation"])
                        # regardless, we've now processed this word
                        pbar.update(1)

                    # Save partial data to disk after each batch
                    with open(filtered_file_path, "w", encoding="utf-8") as f:
                        json.dump(filtered_data, f, indent=4, ensure_ascii=False)

                    # Clear the batch
                    batch.clear()
                    batch_indices.clear()

            # Process any leftover in the batch (if not a multiple of 10)
            if batch:
                results = validate_batch_of_translations(batch)
                for (idx_in_batch, result) in enumerate(results):
                    if result:  # "yes"
                        original_index = batch_indices[idx_in_batch]
                        w = words[original_index]
                        filtered_data[category][level].append(w)
                        existing_translations.add(w["english_translation"])
                    # we've now processed this word
                    pbar.update(1)

                # Save partial data to disk after leftover batch
                with open(filtered_file_path, "w", encoding="utf-8") as f:
                    json.dump(filtered_data, f, indent=4, ensure_ascii=False)

                # Clear the leftover batch
                batch.clear()
                batch_indices.clear()

print(f"\nFiltered translations saved to: {filtered_file_path}")
