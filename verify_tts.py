import pyttsx3
import pygame
import os
import time

def test_tts():
    print("Testing TTS Engine...")
    engine = pyttsx3.init()
    voices = engine.getProperty('voices')
    if not voices:
        print("Error: No voices found")
        return False
    
    print(f"Found {len(voices)} voices.")
    engine.setProperty('voice', voices[0].id)
    engine.setProperty('rate', 200)
    
    output_file = "test_output.wav"
    if os.path.exists(output_file):
        os.remove(output_file)
        
    print("Saving to file...")
    engine.save_to_file("This is a verification test of the VoiceForge engine.", output_file)
    engine.runAndWait()
    
    if os.path.exists(output_file):
        print(f"Success: {output_file} created. Size: {os.path.getsize(output_file)} bytes")
        
        print("Testing Pygame Audio...")
        try:
            pygame.mixer.init()
            pygame.mixer.music.load(output_file)
            print("Successfully loaded audio file with pygame.")
            pygame.mixer.music.unload()
            return True
        except Exception as e:
            print(f"Pygame Error: {e}")
            return False
    else:
        print("Error: File not created.")
        return False

if __name__ == "__main__":
    if test_tts():
        print("\nVerification PASSED")
    else:
        print("\nVerification FAILED")
