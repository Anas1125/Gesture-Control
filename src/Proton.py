import speech_recognition as sr
from datetime import date
import time
import webbrowser
import datetime
from pynput.keyboard import Key, Controller
import pyautogui
import sys
import os
import pyttsx3
from os import listdir
from os.path import isfile, join
import smtplib
import wikipedia
import Gesture_Controller
import app
from threading import Thread
from difflib import get_close_matches


#-------------Object Initialization---------------
today = date.today()
r = sr.Recognizer()
keyboard = Controller()


# ----------------Variables------------------------

file_exp_status = False
files =[]
path = ''
is_awake = True

# ------------------Functions----------------------
import queue
speech_queue = queue.Queue()

import pythoncom   # ✅ ADD THIS

def _speech_worker():
    print("Speech worker started!")

    pythoncom.CoInitialize()   # ✅ VERY IMPORTANT

    tts = pyttsx3.init()
    tts.setProperty('rate', 175)
    voices = tts.getProperty('voices')
    tts.setProperty('voice', voices[0].id)

    while True:
        audio = speech_queue.get()
        if audio is None:
            break
        print(f"Speaking: {audio}")
        try:
            tts.say(audio)
            tts.runAndWait()
        except Exception as e:
            print("Speech error:", str(e))
        speech_queue.task_done()

    pythoncom.CoUninitialize()   # ✅ OPTIONAL (clean shutdown)

speech_thread = Thread(target=_speech_worker, daemon=True)
speech_thread.start()

def reply(audio):
    try:
        app.ChatBot.addAppMsg(audio)
    except:
        pass
    print(audio)
    speech_queue.put(audio)
def wish():
    hour = int(datetime.datetime.now().hour)

    if hour>=0 and hour<12:
        reply("Good Morning!")
    elif hour>=12 and hour<18:
        reply("Good Afternoon!")   
    else:
        reply("Good Evening!")  
    
    time.sleep(0.5)
    reply("I am Proton, how may I help you?")

# Audio to String
def record_audio():
    with sr.Microphone() as source:
        print("Listening...")
        r.pause_threshold = 0.7
        r.energy_threshold = 300
        r.dynamic_energy_threshold = True
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=4)
            try:
                voice_data = r.recognize_google(audio, language='en-IN')
                print("You said:", voice_data)
                return voice_data.lower()
            except sr.RequestError:
                reply('Please check your Internet connection')
                return ""
            except sr.UnknownValueError:
                return ""
        except sr.WaitTimeoutError:
            return ""
        except Exception as e:
            print("Record error:", str(e))
            time.sleep(0.5)
            return ""   

# Executes Commands (input: string)
def respond(voice_data):
    global file_exp_status, files, is_awake, path
    print(voice_data)
    voice_data = voice_data.replace('proton','')
    app.eel.addUserMsg(voice_data)

    if is_awake==False:
        if 'wake up' in voice_data:
            is_awake = True
            wish()

    # STATIC CONTROLS
    elif 'hello' in voice_data or 'hi' in voice_data:
        wish()

    elif 'what is your name' in voice_data:
        reply('My name is Proton!')

    elif 'date' in voice_data:
        reply(today.strftime("%B %d, %Y"))

    elif 'time' in voice_data:
        reply(str(datetime.datetime.now()).split(" ")[1].split('.')[0])

    elif 'search' in voice_data:
        reply('Searching for ' + voice_data.split('search')[1])
        url = 'https://google.com/search?q=' + voice_data.split('search')[1]
        try:
            webbrowser.get().open(url)
            reply('This is what I found Sir')
        except:
            reply('Please check your Internet')

    elif 'location' in voice_data:
        reply('Which place are you looking for ?')
        temp_audio = record_audio()
        app.eel.addUserMsg(temp_audio)
        reply('Locating...')
        url = 'https://google.nl/maps/place/' + temp_audio + '/&amp;'
        try:
            webbrowser.get().open(url)
            reply('This is what I found Sir')
        except:
            reply('Please check your Internet')

    elif 'bye' in voice_data or 'by' in voice_data or 'boy' in voice_data:
        reply("Good bye Sir! Have a nice day.")
        if Gesture_Controller.GestureController.gc_mode:
            Gesture_Controller.GestureController.gc_mode = 0
        app.ChatBot.close()
        sys.exit()

    elif ('exit' in voice_data) or ('terminate' in voice_data):
        if Gesture_Controller.GestureController.gc_mode:
            Gesture_Controller.GestureController.gc_mode = 0
        app.ChatBot.close()
        #sys.exit() always raises SystemExit, Handle it in main loop
        sys.exit()
        
    
    # DYNAMIC CONTROLS
    elif 'start video' in voice_data:
        if Gesture_Controller.GestureController.gc_mode:
            reply('Gesture recognition is already active')
        else:
            gc = Gesture_Controller.GestureController()
            t = Thread(target = gc.start)
            t.start()
            reply('Launched Successfully')

    elif ('stop video' in voice_data) or ('top gesture recognition' in voice_data):
        if Gesture_Controller.GestureController.gc_mode:
            Gesture_Controller.GestureController.gc_mode = 0
            reply('Gesture recognition stopped')
        else:
            reply('Gesture recognition is already inactive')
        
    elif 'copy' in voice_data:
        with keyboard.pressed(Key.ctrl):
            keyboard.press('c')
            keyboard.release('c')
        reply('Copied')
          
    elif 'page' in voice_data or 'pest'  in voice_data or 'paste' in voice_data:
        with keyboard.pressed(Key.ctrl):
            keyboard.press('v')
            keyboard.release('v')
        reply('Pasted')
        
    # File Navigation (Default Folder set to C://)
    elif 'list' in voice_data:
        counter = 0
        path = 'C://'
        files = listdir(path)
        filestr = ""
        for f in files:
            counter+=1
            print(str(counter) + ':  ' + f)
            filestr += str(counter) + ':  ' + f + '<br>'
        file_exp_status = True
        reply('These are the files in your root directory')
        app.ChatBot.addAppMsg(filestr)

    elif 'open settings' in voice_data:
        os.system('start ms-settings:')
        reply('Opening settings')
        time.sleep(1)

    elif 'open google' in voice_data:
        webbrowser.open("https://www.google.com")
        reply('Opening Google')
        time.sleep(1)

    elif 'open notepad' in voice_data:
        os.system('start notepad')
        reply('Opening Notepad')
        time.sleep(1)

    elif 'go home' in voice_data:
        pyautogui.hotkey('win', 'd')
        reply('Going to desktop')
        time.sleep(1)

    elif 'lock' in voice_data:
        pyautogui.hotkey('win', 'l')
        reply('Locking computer')
        time.sleep(1)

    elif 'minimise' in voice_data:
        pyautogui.hotkey('win', 'down')
        reply('Minimizing window')
        time.sleep(1)

    elif 'maximize' in voice_data:
        pyautogui.hotkey('win', 'up')
        reply('Maximizing window')
        time.sleep(1)

    elif 'close window' in voice_data:
        pyautogui.hotkey('alt', 'f4')
        reply('Closing window')
        time.sleep(1)

    elif 'switch window' in voice_data:
        pyautogui.hotkey('alt', 'tab')
        reply('Switching window')
        time.sleep(1)

    elif 'hello' in voice_data:
        wish()

    elif 'how are you' in voice_data:
        reply('I am functioning perfectly Sir! How can I assist you today?')

    elif 'what is your name' in voice_data:
        reply('My name is Proton!')


    elif file_exp_status == True:
        counter = 0   
        if 'open' in voice_data:
            if isfile(join(path,files[int(voice_data.split(' ')[-1])-1])):
                os.startfile(path + files[int(voice_data.split(' ')[-1])-1])
                file_exp_status = False
            else:
                try:
                    path = path + files[int(voice_data.split(' ')[-1])-1] + '//'
                    files = listdir(path)
                    filestr = ""
                    for f in files:
                        counter+=1
                        filestr += str(counter) + ':  ' + f + '<br>'
                        print(str(counter) + ':  ' + f)
                    reply('Opened Successfully')
                    app.ChatBot.addAppMsg(filestr)
                    
                except:
                    reply('You do not have permission to access this folder')
                                    
        if 'back' in voice_data:
            filestr = ""
            if path == 'C://':
                reply('Sorry, this is the root directory')
            else:
                a = path.split('//')[:-2]
                path = '//'.join(a)
                path += '//'
                files = listdir(path)
                for f in files:
                    counter+=1
                    filestr += str(counter) + ':  ' + f + '<br>'
                    print(str(counter) + ':  ' + f)
                reply('ok')
                app.ChatBot.addAppMsg(filestr)
    elif 'open youtube' in voice_data:
        webbrowser.open("https://www.youtube.com")
        reply('Opening YouTube')

    elif 'open netflix' in voice_data:
        webbrowser.open("https://www.netflix.com")
        reply('Opening Netflix')

    elif 'open instagram' in voice_data:
        webbrowser.open("https://www.instagram.com")
        reply('Opening Instagram')

    elif 'volume up' in voice_data:
        for i in range(5):
            pyautogui.press('volumeup')
        reply('Volume increased')

    elif 'volume down' in voice_data:
        for i in range(5):
            pyautogui.press('volumedown')
        reply('Volume decreased')

    elif 'mute' in voice_data:
        pyautogui.press('volumemute')
        reply('Muted')

    elif 'screenshot' in voice_data:
        screenshot = pyautogui.screenshot()
        screenshot_path = os.path.join(os.path.expanduser("~"), "Desktop", "screenshot.png")
        screenshot.save(screenshot_path)
        reply('Screenshot saved to your desktop')

    elif 'reminder' in voice_data:
        reply('What should I remind you about?')
        reminder_text = record_audio()
        reply('In how many minutes?')
        minutes_audio = record_audio()
        try:
            minutes = int(''.join(filter(str.isdigit, minutes_audio)))
            reply(f'Okay! I will remind you about {reminder_text} in {minutes} minutes')
            def reminder_thread():
                time.sleep(minutes * 60)
                reply(f'Reminder: {reminder_text}')
            t = Thread(target=reminder_thread)
            t.start()
        except:
            reply('Sorry, I could not understand the time')

    elif 'joke' in voice_data:
        jokes = [
            "Why don't scientists trust atoms? Because they make up everything!",
            "Why did the computer go to the doctor? Because it had a virus!",
            "Why do programmers prefer dark mode? Because light attracts bugs!",
            "I told my computer I needed a break. Now it won't stop sending me Kit-Kat ads.",
            "Why was the math book sad? It had too many problems!"
        ]
        import random
        reply(random.choice(jokes))
               
    else:
        command_list = ['hello', 'date', 'time', 'search', 'location', 'bye', 'exit', 
            'start video', 'stop video', 'copy', 'paste', 'list', 
            'open youtube', 'open netflix', 'open instagram', 'open notepad',
            'open google', 'open settings', 'volume up', 'volume down', 
            'mute', 'screenshot', 'reminder', 'joke', 'go home', 
            'minimize', 'maximize', 'close window', 'switch window', 'lock']
    
        cleaned = voice_data = voice_data.replace('proton','').replace('total','').replace('protein','').replace('proven','').strip()
        match = get_close_matches(cleaned, command_list, n=1, cutoff=0.6)
        if match:
            reply(f'Did you mean {match[0]}? trying that!')
            respond('proton ' + match[0])
        else:
            reply('I am not functioned to do this!')
# ------------------Driver Code--------------------
t1 = Thread(target = app.ChatBot.start)
t1.start()


# Lock main thread until Chatbot has started
while not app.ChatBot.started:
    time.sleep(0.5)

wish()
voice_data = None
while True:
    try:
        if app.ChatBot.isUserInput():
            voice_data = app.ChatBot.popUserInput()
        else:
            voice_data = record_audio()
            if not voice_data:
                continue

        if 'proton' in voice_data or 'total' in voice_data or 'protein' in voice_data or 'proven' in voice_data or 'bhutan' in voice_data or 'button' in voice_data or 'newton' in voice_data:
            try:
                respond(voice_data)
            except SystemExit:
                reply("Exit Successful")
                break
            except Exception as e:
                print("Error in respond:", str(e))
                continue  # ← keep listening, don't break!

    except Exception as e:
        print("Listening error:", str(e))
        time.sleep(0.5)
        continue