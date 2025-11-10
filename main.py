# File: main.py
import os
import ast
import time
import traceback
from dotenv import load_dotenv
import google.generativeai as genai

# --- NEW API KEY CONFIGURATION ---
# We load the .env file and configure the model ONCE, right here.
load_dotenv()
try:
    genai.configure(api_key=os.getenv("api_key"))
    # Initialize the Gemini model
    gemini_model = genai.GenerativeModel('gemini-2.0-flash') # Or 'gemini-pro'
    print("--- Gemini API configured successfully. ---")
except Exception as e:
    print(f"!!!!!!!!!!!!!!!!! FAILED TO CONFIGURE GEMINI API !!!!!!!!!!!!!!!!!!")
    print(f"Error: {e}")
    print("Please check your .env file and API key.")
    print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
    gemini_model = None
# ---------------------------------

# Now we can safely import our other files
from PIL import Image
from vector_emb import get_best_match
from object_crop import crop_and_save_objects
from prompt_chain import multi_level_cot
from draw_box import draw_box_on_image
from blip2.blip2_inference import generate_features


# --- FUNCTION 1 (FOR THE SERVER) ---
def run_model(image_path, task_prompt):
    """
    Runs the full model pipeline on an image and a text prompt.
    Returns the path to the output image.
    """
    try:
        # Check if model failed to load
        if gemini_model is None:
            raise Exception("Gemini model is not configured. Check server logs.")

        print("--- CHECKPOINT 1: run_model started. ---")
        output_dir = "cropped_objects"
        os.makedirs(output_dir, exist_ok=True)
        
        # 1. Crop objects
        crop_and_save_objects(image_path, output_dir)
        print("--- CHECKPOINT 2: Objects cropped. ---")

        # 2. Refine prompt
        # --- THIS IS THE CHANGE ---
        # We now pass the model as an argument
        print(task_prompt)
        required_desc = multi_level_cot(task_prompt)
        print(f"--- CHECKPOINT 3: Prompt refined. New prompt: {required_desc} ---") 

        # 3. Generate captions
        folder_path = "./cropped_objects"
        captions = {}
        if os.path.exists(folder_path) and os.path.isdir(folder_path):
            filenames = os.listdir(folder_path)
            print(f"--- CHECKPOINT 4: Found {len(filenames)} files in cropped_objects. ---")
            
            for filename in filenames:
                if filename.lower().endswith((".jpg", ".jpeg", ".png")):
                    print(f"--- Processing {filename}... ---")
                    relative_path = os.path.join(folder_path, filename)
                    text_desc = generate_features(relative_path)
                    num = ''.join(filter(str.isdigit, filename))
                    if num:
                        captions[text_desc] = num
            
            print("--- CHECKPOINT 5: All captions generated. ---")
        
        if not captions:
            print("--- ERROR: No captions were generated. ---")
            return None

        # 4. Find best match
        req_ind = get_best_match(list(captions.keys()), required_desc)
        print(f"--- CHECKPOINT 6: Best match found: {req_ind} ---")
        
        # 5. Get coordinates
        with open("coordinates.txt") as data:
            raw_dict = ast.literal_eval(data.read())
            coord_dict = {str(k): v for k, v in raw_dict.items()}
        
        best_match_num = captions[req_ind]
        coordinates = coord_dict[best_match_num]
        print("--- CHECKPOINT 7: Coordinates retrieved. ---")

        # 6. Draw box
        output_filename = f"static/result_{int(time.time())}.jpeg"
        draw_box_on_image(image_path, coordinates, output_filename)
        print(f"--- CHECKPOINT 8: Final image saved to {output_filename}. ---")
        
        return output_filename

    except Exception as e:
        print(f"\n!!!!!!!!!!!!!!!!! AN ERROR OCCURRED !!!!!!!!!!!!!!!!!!")
        print(f"ERROR: {e}")
        traceback.print_exc()
        print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!\n")
        return None

# --- FUNCTION 2 (FOR TESTING IN TERMINAL) ---
def main():
    path = input("enter the path of the image: ")
    task = input("enter the task: ")
    if gemini_model is None:
        print("Cannot run main: Gemini model not configured.")
        return
        
    result_image = run_model(path, task)
    if result_image:
        print(f"Processing complete. Output saved to: {result_image}")
    else:
        print("Processing failed.")

# --- THIS IS THE CRITICAL PART ---
if __name__ == "__main__":
    main()