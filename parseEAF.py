#This is a script to generate a complete transcript from an EAF file. 
#run dependency check
import depcheck
import os
import xml.etree.ElementTree as ET
from py3langid.langid import LanguageIdentifier, MODEL_FILE

path = os.path.dirname((os.path.abspath(__file__))) #setroot
input_folder = os.path.join(path, 'input') #use full contents of input folder

def check_lang(text):
    identifier = LanguageIdentifier.from_model_file(MODEL_FILE,norm_probs=True)
    output = identifier.classify(text)
    if output[1] < 0.95:
        return "unknown"
    else:
        return output[0]

def resolve_start_time(annotation_element, time_slots, annotation_elements, visited=None):
    if annotation_element is None:
        return None
    if visited is None:
        visited = set()

    annotation_id = annotation_element.get("ANNOTATION_ID")
    if annotation_id is not None:
        if annotation_id in visited:
            return None
        visited.add(annotation_id)

    if annotation_element.tag == "ALIGNABLE_ANNOTATION":
        start_slot = annotation_element.get("TIME_SLOT_REF1")
        return time_slots.get(start_slot) if start_slot is not None else None

    if annotation_element.tag == "REF_ANNOTATION":
        parent_id = annotation_element.get("ANNOTATION_REF")
        if parent_id is None:
            return None
        parent_element = annotation_elements.get(parent_id)
        return resolve_start_time(
            parent_element, time_slots, annotation_elements, visited
        )

    return None

def pick_tiers(tiers, file):
    print ("\nSelect the tiers you would like to keep for file: " + file)
    tier_names = [tier.attrib.get('TIER_ID', '') for tier in tiers]
    for number, tier in enumerate(tiers, start=1):
        tier_id = tier.attrib.get('TIER_ID', '')
        print(f"\n{number}. {tier_id}") #print the first item in the tier, so you can see what it contains
        first_annotation = tier.find('ANNOTATION')
        if first_annotation is not None:
            alignable = first_annotation.find('ALIGNABLE_ANNOTATION')
            if alignable is not None:
                text = alignable.findtext('ANNOTATION_VALUE')
                if text:
                    print(f"First item: {text}")
        else:
            print(f"No items found.")
        #find the language of each tier, because that matters for my usage
        all_text = ""
        for annotation in tier.findall('ANNOTATION'):
            alignable = annotation.find('ALIGNABLE_ANNOTATION')
            if alignable is not None:
                text = alignable.findtext('ANNOTATION_VALUE')
                if text:
                    all_text += text + " "
        lang = check_lang(all_text)
        print(f"Language: {lang}")
            
    while True:
        selection = input(
            "\nEnter tier numbers separated by commas " #Prompt the user to select tiers by their numbers
            "(for example: 1,3): "
        )
        try:
            selected_numbers = [
                int(number.strip()) for number in selection.split(",") #Convert str to int
            ]
            selected_names = [
                tier_names[number - 1]
                for number in selected_numbers
                if 1 <= number <= len(tier_names)
            ]
            if len(selected_names) == len(selected_numbers): # Check validity
                return selected_names
        except ValueError:
            pass
        print("Invalid selection. Please choose valid tier numbers.")
 
def parse_eaf(input_path):
    for file in os.listdir(input_path):
        if file.endswith('.eaf'):
            timed_sents = []
            tiers = []
            time_slots = {}
            with open(os.path.join(input_path, file), 'r') as f:
                tree = ET.parse(f)
                root = tree.getroot()
                for child in root:
                    if child.tag == 'TIER':
                        tiers.append(child)
                for slot in root.findall("./TIME_ORDER/TIME_SLOT"):
                    slot_id = slot.get("TIME_SLOT_ID")
                    time_value = slot.get("TIME_VALUE")
                    if slot_id is not None and time_value is not None:
                        time_slots[slot_id] = int(time_value)
                annotation_elements = {
                    element.get("ANNOTATION_ID"): element
                    for element in root.iter()
                    if element.tag in ("ALIGNABLE_ANNOTATION", "REF_ANNOTATION")
                    and element.get("ANNOTATION_ID") is not None
                }
            selected_names = pick_tiers(tiers, file)
            print ("Selected tiers: ", selected_names)
            # Pull the text from the selected tiers and interlace them into a single transcript
            for tier in tiers:
                tier_name = tier.attrib.get('TIER_ID', '')
                if tier_name not in selected_names:
                    continue
                annotations = tier.findall('ANNOTATION')
                for annotation in annotations:
                    annotation_element = annotation.find('ALIGNABLE_ANNOTATION')
                    if annotation_element is None:
                        annotation_element = annotation.find('REF_ANNOTATION')
                    if annotation_element is None:
                        continue

                    text = annotation_element.findtext('ANNOTATION_VALUE').strip()
                    if not text:
                        continue

                    start_time = resolve_start_time(
                        annotation_element, time_slots, annotation_elements
                    )
                    if start_time is None:
                        print(
                            f"Skipping annotation from tier '{tier_name}' "
                            "because its start time could not be resolved."
                        )
                        continue
                    timed_sents.append((start_time, text))

            timed_sents.sort(key=lambda segment: segment[0])
            transcript = " ".join(text for _, text in timed_sents)
            transcript_file_name = f"{os.path.splitext(file)[0]}.txt"
            transcript_file_path = os.path.join(path, "output", transcript_file_name)
            with open(transcript_file_path, "w", encoding="utf-8") as f:
                f.write(transcript)
            #delete the original file after processing
            os.remove(os.path.join(input_path, file))
                
if __name__ == "__main__":
    parse_eaf(input_folder)