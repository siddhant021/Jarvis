import pyttsx3
import speech_recognition as sr
import eel
import time

def speak(text):
    text = str(text)
    engine = pyttsx3.init('sapi5')
    voices = engine.getProperty('voices') 
    engine.setProperty('voice', voices[1].id)
    engine.setProperty('rate', 174)
    eel.DisplayMessage(text)
    engine.say(text)
    eel.receiverText(text)
    engine.runAndWait()



def takecommand():

    r = sr.Recognizer()

    with sr.Microphone() as source:
        print('listening....')
        eel.DisplayMessage('listening....')
        r.pause_threshold = 1
        r.adjust_for_ambient_noise(source)
        audio = r.listen(source, 10, 6)

    try:
        print('recognizing')
        eel.DisplayMessage('recognizing....')
        query = r.recognize_google(audio, language='en-in')
        print(f"user said: {query}")
        eel.DisplayMessage(query)
        # time.sleep(2)
       
    except Exception as e:
        return ""
    
    return query.lower()

@eel.expose
def allCommands(message=1):

    if message == 1:
        query = takecommand()
        print(query)
        eel.senderText(query)
    else:
        query = message
        eel.senderText(query)
    
    try:
        if query:
            if "open" in query:
                from engine.features import openCommand
                openCommand(query)
            elif "send message" in query or "call" in query:
                from engine.features import findContact, whatsAppMessage,whatsAppCall
                Phone, name = findContact(query)
                if Phone != 0:
                    if "send message" in query:
                        speak("What message to send?")
                        message_text = takecommand()
                        whatsAppMessage(Phone, name, message_text)
                    else :
                        whatsAppCall(Phone, name)
                    
            elif "google search" in query:
                # query = query.replace("google search", "").strip()
                from engine.features import SearchGoogle
                SearchGoogle(query)
            elif "on youtube" in query:
                from engine.features import PlayYoutube
                PlayYoutube(query)
            elif "screenshot" in query:
                from engine.features import screenshot
                screenshot()
            elif "generate image" in query:
                 from engine.features import generateImage
                 generateImage(query)
            else:
                from engine.features import chatBot
                chatBot(query)
        else:
            speak("No command was given.")
    except Exception as e:
        print(f"An error occurred: {e}")
        speak("Sorry, something went wrong.")
    
    eel.ShowHood()