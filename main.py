import os  # Read API keys from environment variables.
import speech_recognition as sr  # Capture and transcribe spoken commands.
import pyttsx3  # Speak Jarvis's replies aloud.
import webbrowser  # Open requested websites and songs.
import musiclibrary  # Look up the user's saved music links.
import requests  # Fetch news headlines.
from pathlib import Path  # Locate psw.env beside this file.
from dotenv import load_dotenv  # Load saved API keys from psw.env.
from client import ask_jarvis  # Send general questions to the OpenAI client.

load_dotenv(Path(__file__).with_name("psw.env"))  # Load keys from this project's env file.
newsApi = os.getenv("news_api_key", "")  # Read the news service key.


def speak(text):  # Convert text replies into speech.
    engine = pyttsx3.init()  # Create a speech engine for this reply.
    engine.setProperty("rate", 170)  # Set the speaking speed.
    engine.say(text)  # Queue the text for speech.
    engine.runAndWait()  # Play the queued speech.
    engine.stop()  # Release the speech engine.


def processCommand(c):  # Handle one recognized voice command.
    original_command = c.strip()  # Keep the user's original wording for OpenAI.
    c = original_command.lower()  # Normalize a copy for command matching.

    if "open google" in c:  # Check whether Google was requested.
        webbrowser.open("https://google.com")  # Open Google in the browser.

    elif "open youtube" in c:  # Check whether YouTube was requested.
        webbrowser.open("https://youtube.com")  # Open YouTube in the browser.

    elif "open facebook" in c:  # Check whether Facebook was requested.
        webbrowser.open("https://facebook.com")  # Open Facebook in the browser.

    elif "open linkedin" in c:  # Check whether LinkedIn was requested.
        webbrowser.open("https://linkedin.com")  # Open LinkedIn in the browser.

    elif c.startswith("play "):  # Check for a song request with a title.
        song = c.replace("play ", "", 1).strip()  # Extract the requested song.

        if song in musiclibrary.music:  # Check the saved music catalog.
            link = musiclibrary.music[song]  # Get the song's web link.
            webbrowser.open(link)  # Open the song link.
        else:  # Handle song titles that are not in the catalog.
            speak("Sorry, I couldn't find that song.")  # Explain that no match was found.

    elif c == "play":  # Handle a play command without a song title.
        speak("Please tell me which song to play.")  # Ask for the missing song title.

    elif "news" in c:  # Check whether the user asked for news.
        if not newsApi:  # Avoid making a request without a configured key.
            speak("The news API key is missing from psw.env.")  # Explain the setup issue.
            return  # Finish handling this command.

        speak("Fetching latest news.")  # Tell the user the request is starting.

        url = "https://newsapi.org/v2/top-headlines"  # Set the news endpoint.
        params = {  # Prepare the news request parameters.
            "country": "us",  # Request headlines from the United States.
            "apiKey": newsApi,  # Authenticate with the saved news key.
            "pageSize": 5,  # Limit the response to five headlines.
        }

        try:  # Handle news network errors without stopping Jarvis.
            r = requests.get(url, params=params, timeout=10)  # Request the headlines.
            r.raise_for_status()  # Raise an error for failed HTTP responses.
            data = r.json()  # Parse the response body as JSON.
            if not isinstance(data, dict) or data.get("status") != "ok":  # Check whether the news service accepted the request.
                message = data.get("message") if isinstance(data, dict) else None  # Read a safe API error message.
                speak(message or "The news service could not fetch headlines.")  # Explain the API error.
                return  # Finish handling this command.
            articles = data.get("articles") or []  # Read the returned articles.

            if not articles:  # Check whether the response has headlines.
                speak("No news found.")  # Tell the user there are no headlines.
                return  # Finish handling this command.

            for article in articles:  # Read each returned headline.
                title = article.get("title")  # Get the headline text.
                if title and title != "[Removed]":  # Skip missing or removed titles.
                    speak(title)  # Read the headline aloud.

        except requests.exceptions.RequestException as e:  # Catch connection and HTTP errors.
            print("News request failed:", type(e).__name__)  # Avoid printing the key in the request URL.
            speak("I couldn't fetch the news. Check your connection and API key.")  # Explain the failure.
        except ValueError as e:  # Catch invalid JSON responses.
            print("Invalid news response:", e)  # Show why the response could not be read.
            speak("The news service returned an invalid response.")  # Explain the response issue.

    else:  # Send commands not handled above to the OpenAI assistant.
        try:  # Handle API errors without ending the listening loop.
            answer = ask_jarvis(original_command)  # Ask OpenAI to answer the spoken command.
            print("Jarvis:", answer)  # Show the reply in the terminal.
            if answer:  # Check that OpenAI returned a reply.
                speak(answer)  # Read the reply aloud.
        except Exception as e:  # Catch errors such as missing keys or API failures.
            status_code = getattr(e, "status_code", None)  # Read the HTTP status without exposing the key.
            if status_code == 401:  # Handle keys rejected by OpenAI.
                print("OpenAI rejected the API key. Check openai_api_key in psw.env.")  # Give safe setup guidance.
                speak("OpenAI rejected the API key. Please check psw.env.")  # Tell the user how to fix authentication.
            elif status_code == 429:  # Distinguish billing limits from request throttling.
                error_code = getattr(e, "code", None)  # Read the safe API error code.
                error_type = getattr(e, "type", None)  # Read the safe API error type.
                print("OpenAI returned HTTP 429. Code:", error_code or "not provided", "Type:", error_type or "not provided")  # Show diagnosis without request details.
                speak("OpenAI reported a rate or usage limit. Check the terminal for details.")  # Explain the failure.
            else:  # Report other failures without printing request details.
                print("OpenAI request failed:", type(e).__name__)  # Show only the error type.
                speak("Sorry, I couldn't reach the assistant service.")  # Give a short spoken error.


if __name__ == "__main__":  # Run the voice assistant only when started directly.
    speak("Initializing Jarvis")  # Announce that Jarvis is starting.

    r = sr.Recognizer()  # Create the speech recognition controller.
    r.energy_threshold = 300  # Set the minimum sound level for speech.
    r.dynamic_energy_threshold = True  # Let recognition adjust to room noise.
    r.pause_threshold = 1  # End speech after one second of silence.

    while True:  # Keep listening for the wake word.
        try:  # Handle expected speech recognition errors.
            with sr.Microphone() as source:  # Open the microphone for the wake word.
                print("Listening for wake word...")  # Show the current listening state.
                r.adjust_for_ambient_noise(source, duration=1)  # Calibrate for room noise.
                audio = r.listen(source, timeout=5, phrase_time_limit=8)  # Capture speech.
            word = r.recognize_google(audio)  # Convert the captured audio to text.
            print("Heard:", word)  # Display the recognized words.

            if "jarvis" in word.lower():  # Check whether the wake word was spoken.
                print("Wake word detected")  # Confirm activation in the terminal.
                speak("Yes, I'm listening")  # Respond before capturing the command.

                with sr.Microphone() as source:  # Reopen the microphone for the command.
                    print("Jarvis Active...")  # Show that Jarvis is ready for a command.
                    audio = r.listen(source, timeout=6, phrase_time_limit=5)  # Capture command audio.
                command = r.recognize_google(audio)  # Convert command audio to text.
                print("Command:", command)  # Display the recognized command.
                processCommand(command)  # Run the matching assistant action.

        except sr.WaitTimeoutError:  # Handle silence before speech begins.
            print("No speech detected. Try again.")  # Prompt the user to speak again.
        except sr.UnknownValueError:  # Handle speech that could not be understood.
            print("Sorry, I couldn't understand.")  # Report the recognition issue.
        except sr.RequestError as e:  # Handle errors from Google's speech service.
            print("Google API error:", e)  # Show the speech service error.
