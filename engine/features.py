import os
from pipes import quote
import re
import sqlite3
import struct
import subprocess
import time
import webbrowser
from playsound import playsound
import eel
import pyaudio
import pyautogui
from engine.command import speak
from engine.config import ASSISTANT_NAME
# Playing assiatnt sound function
import pywhatkit as kit
import pvporcupine

from engine.helper import extract_yt_term, remove_words
from hugchat import hugchat

con = sqlite3.connect("jarvis.db")
cursor = con.cursor()

@eel.expose
def playAssistantSound():
    music_dir = "www\\assets\\audio\\start_sound.mp3"
    playsound(music_dir)

    
def openCommand(query):
    query = query.replace(ASSISTANT_NAME,"")
    query = query.replace("open","")
    query.lower()
    
    app_name = query.strip()

    if app_name != "":

        try:
            cursor.execute( 
                'SELECT path FROM sys_command WHERE name IN (?)', (app_name,))
            results = cursor.fetchall()

            if len(results) != 0:
                speak("Opening "+query)
                os.startfile(results[0][0])

            elif len(results) == 0: 
                cursor.execute(
                'SELECT url FROM web_command WHERE name IN (?)', (app_name,))
                results = cursor.fetchall()
                
                if len(results) != 0:
                    speak("Opening "+query)
                    webbrowser.open(results[0][0])

                else:
                    speak("Opening "+query)
                    try:
                        os.system('start '+query)
                    except:
                        speak("not found")
        except:
            speak("some thing went wrong")

def PlayYoutube(query):
    search_term = extract_yt_term(query)
    speak("Playing "+search_term+" on YouTube")
    kit.playonyt(search_term)

def hotword():
    porcupine=None
    paud=None
    audio_stream=None
    try:
       
        # pre trained keywords    
        porcupine=pvporcupine.create(keywords=["jarvis"]) 
        paud=pyaudio.PyAudio()
        audio_stream=paud.open(rate=porcupine.sample_rate,channels=1,format=pyaudio.paInt16,input=True,frames_per_buffer=porcupine.frame_length)
        
        # loop for streaming
        while True:
            keyword=audio_stream.read(porcupine.frame_length)
            keyword=struct.unpack_from("h"*porcupine.frame_length,keyword)

            # processing keyword comes from mic 
            keyword_index=porcupine.process(keyword)

            # checking first keyword detetcted for not
            if keyword_index>=0:
                print("hotword detected")

                # pressing shorcut key win+j
                import pyautogui as autogui
                autogui.keyDown("win")
                autogui.press("j")
                time.sleep(2)
                autogui.keyUp("win")
                
    except:
        if porcupine is not None:
            porcupine.delete()
        if audio_stream is not None:
            audio_stream.close()
        if paud is not None:
            paud.terminate()


def SearchGoogle(query):
    speak("Searching "+query+" on google")
    webbrowser.open(f"https://www.google.com/search?q={query}")


def findContact(query):
    
    words_to_remove = [ASSISTANT_NAME, 'make', 'a', 'to', 'phone', 'call', 'send', 'message', 'wahtsapp', 'video','voice','tu']
    query = remove_words(query, words_to_remove)

    try:
        query = query.strip().lower()
        cursor.execute("SELECT Phone FROM contacts WHERE LOWER(name) LIKE ? OR LOWER(name) LIKE ?", ('%' + query + '%', query + '%'))
        results = cursor.fetchall()
        print(results[0][0])
        mobile_number_str = str(results[0][0])

        if not mobile_number_str.startswith('+91'):
            mobile_number_str = '+91' + mobile_number_str

        return mobile_number_str, query
    except:
        speak('not exist in contacts')
        return 0, 0
    
def whatsAppMessage(phone, name, message):
    speak(f"Sending message to {name}")
    encoded_message =message
    whatsapp_url = f"whatsapp://send?phone={phone}&text={encoded_message}"
    command = f'start "" "{whatsapp_url}"'
    subprocess.run(command, shell=True)
    time.sleep(3)
    pyautogui.press('enter')
    speak(f"Message sent Successfully to {name}.")


def whatsAppCall(phone, name):
    speak(f"Calling to {name}")
    whatsapp_url = f"whatsapp://call?phone={phone}"
    full_command = f'start "" "{whatsapp_url}"'
    subprocess.run(full_command, shell=True)
    time.sleep(5)


def screenshot() -> None:
    """Takes a screenshot and saves it."""
    img = pyautogui.screenshot()
    img_path = os.path.expanduser("~\\Pictures\\screenshot.png")
    img.save(img_path)
    print(f"Screenshot saved as {img_path}.")
    speak("I've taken screenshot, please check it")



def generateImage(prompt):
    import google.generativeai as genai
    from google.generativeai.types import GenerateContentResponse
    from PIL import Image
    from io import BytesIO
    import base64
    import os

    genai.configure(api_key="AIzaSyAUlZzQPxGUFMUPlQPskKxHIWgAjJZED9w")
   
    try:
        model = genai.GenerativeModel(model_name="gemini-2.0-flash-preview-image-generation")

        response = model.generate_content(
            contents=prompt,
            generation_config={"response_modalities": ["TEXT", "IMAGE"]}
        )

        if not response.candidates:
            print("No candidates found in the response. This might indicate an issue with the prompt or API.")
            if response.prompt_feedback:
                print(f"Prompt feedback: {response.prompt_feedback.block_reason}")
            return # Exit if no candidates

        found_image = False
        for part in response.candidates[0].content.parts:
            if part.text:
                print("Generated Text from Gemini:", part.text)
            elif part.inline_data:
                found_image = True
                print("\n--- Image Data Received ---")
                print(f"Inline data MIME type: {part.inline_data.mime_type}") # Check the MIME type
                print(f"Length of base64 encoded data: {len(part.inline_data.data)} bytes")

                try:
                    image_data = part.inline_data.data 
                    print(f"Length of decoded binary data: {len(image_data)} bytes")
                    # Check the first few bytes (magic numbers) to guess file type
                    print(f"First 10 bytes of decoded data (hex): {image_data[:10].hex()}")

                    # Attempt to open the image
                    image = Image.open(BytesIO(image_data))
                    image_filename = 'gemini-generated-image.png'
                    image.save(image_filename)
                    print(f"Image successfully saved as {image_filename}")
                    speak('Image Generated Successfully')
                    image.show()
                    

                except Exception as img_err:
                    print(f"Error processing image data: {img_err}")
                    print("This usually means the decoded data is not a valid image.")
                    # Optionally, save the raw decoded data for manual inspection
                    # with open("debug_raw_image_data.bin", "wb") as f:
                    #     f.write(image_data)
                    # print("Raw decoded image data saved to debug_raw_image_data.bin for inspection.")
            else:
                print("Received an unexpected or empty part in the response.")
                speak('Try Again')

        if not found_image:
            print("No image data found in the response parts, despite requesting it.")
            speak('Try Again')

    except Exception as e:
        print(f"An error occurred during image generation: {e}")
    
def chatBot(query):
    import google.generativeai as genai
    genai.configure(api_key="AIzaSyAUlZzQPxGUFMUPlQPskKxHIWgAjJZED9w")
    model = genai.GenerativeModel("models/gemini-1.5-flash")
    try:
        # Send user query to Gemini
        response = model.generate_content(query)

        # Extract and return text
        if response.text:
            reply = response.text.strip()
            print(reply)
            speak(reply)
            return reply
        else:
            speak("Sorry, I didn't understand that.")
            return "No response from Gemini."
    except Exception as e:
        error_msg = f"Gemini API error: {str(e)}"
        print(error_msg)
        speak("There was an error responding.")
        return error_msg