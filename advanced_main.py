import customtkinter as ctk
import pyttsx3
import piper
import wave
import os
import pygame
import threading
import sys
import re
import numpy as np
from tkinter import messagebox

try:
    pygame.mixer.init()
except Exception as e:
    pass

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class PremiumVoiceForge(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("TTS")
        self.geometry("1100x700")
        
        self.output_file = "output.wav"
        self.piper_model = "en_US-lessac-medium.onnx"
        self.piper_config = "en_US-lessac-medium.onnx.json"
        self.is_generating = False
        
        self.init_engines()
        
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.setup_sidebar()
        self.setup_main_panel()

    def init_engines(self):
        try:
            self.standard_engine = pyttsx3.init()
            self.standard_voices = self.standard_engine.getProperty('voices')
            self.standard_voice_names = [v.name for v in self.standard_voices]
        except:
            self.standard_voice_names = []

        try:
            if os.path.exists(self.piper_model):
                self.neural_voice = piper.PiperVoice.load(self.piper_model, config_path=self.piper_config)
            else:
                self.neural_voice = None
        except:
            self.neural_voice = None

    def setup_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=280, corner_radius=0, fg_color="#1a1a1a")
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(10, weight=1)
        
        self.logo_label = ctk.CTkLabel(self.sidebar, text="TTS", font=("Inter", 24, "bold"), text_color="#3498db")
        self.logo_label.grid(row=0, column=0, padx=30, pady=(40, 10))
        
        self.tagline = ctk.CTkLabel(self.sidebar, text="Neural Synthesis Hub", font=("Inter", 12), text_color="#555")
        self.tagline.grid(row=1, column=0, padx=30, pady=(0, 40))
        
        self.mode_label = ctk.CTkLabel(self.sidebar, text="ENGINE CORE", font=("Inter", 11, "bold"), text_color="#888")
        self.mode_label.grid(row=2, column=0, padx=30, pady=(10, 5), sticky="w")
        
        self.engine_mode = ctk.StringVar(value="Neural")
        self.neural_btn = ctk.CTkRadioButton(self.sidebar, text="AI Neural", variable=self.engine_mode, value="Neural", font=("Inter", 13), command=self.sync_engine_state)
        self.neural_btn.grid(row=3, column=0, padx=40, pady=10, sticky="w")
        
        self.standard_btn = ctk.CTkRadioButton(self.sidebar, text="Fast Mode", variable=self.engine_mode, value="Standard", font=("Inter", 13), command=self.sync_engine_state)
        self.standard_btn.grid(row=4, column=0, padx=40, pady=10, sticky="w")
        
        self.adjust_label = ctk.CTkLabel(self.sidebar, text="ADJUSTMENTS", font=("Inter", 11, "bold"), text_color="#888")
        self.adjust_label.grid(row=5, column=0, padx=30, pady=(30, 5), sticky="w")
        
        self.rate_label = ctk.CTkLabel(self.sidebar, text="Speed: 1.0x", font=("Inter", 12), text_color="#aaa")
        self.rate_label.grid(row=6, column=0, padx=30, pady=(5, 0), sticky="w")
        self.rate_slider = ctk.CTkSlider(self.sidebar, from_=0.5, to=2.0, height=16, fg_color="#333", command=self.update_rate_label)
        self.rate_slider.set(1.0)
        self.rate_slider.grid(row=7, column=0, padx=30, pady=(5, 15), sticky="ew")
        
        self.vol_label = ctk.CTkLabel(self.sidebar, text="Volume: 100%", font=("Inter", 12), text_color="#aaa")
        self.vol_label.grid(row=8, column=0, padx=30, pady=(5, 0), sticky="w")
        self.vol_slider = ctk.CTkSlider(self.sidebar, from_=0, to=1, height=16, fg_color="#333", command=self.update_vol_label)
        self.vol_slider.set(1.0)
        self.vol_slider.grid(row=9, column=0, padx=30, pady=(5, 15), sticky="ew")
        
        self.appearance_mode_optionemenu = ctk.CTkOptionMenu(self.sidebar, values=["Light", "Dark", "System"], command=ctk.set_appearance_mode)
        self.appearance_mode_optionemenu.grid(row=12, column=0, padx=30, pady=(10, 40))
        self.appearance_mode_optionemenu.set("Dark")

    def update_rate_label(self, value):
        self.rate_label.configure(text=f"Speed: {value:.1f}x")

    def update_vol_label(self, value):
        self.vol_label.configure(text=f"Volume: {int(value*100)}%")

    def setup_main_panel(self):
        self.main_content = ctk.CTkFrame(self, fg_color="#242424", corner_radius=0)
        self.main_content.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        self.main_content.grid_columnconfigure(0, weight=1)
        self.main_content.grid_rowconfigure(1, weight=1)
        
        self.header = ctk.CTkFrame(self.main_content, fg_color="transparent")
        self.header.grid(row=0, column=0, padx=50, pady=(40, 20), sticky="ew")
        
        self.welcome = ctk.CTkLabel(self.header, text="Synthesize New Voice", font=("Inter", 28, "bold"), text_color="#eee")
        self.welcome.pack(side="left")
        
        self.input_container = ctk.CTkFrame(self.main_content, fg_color="#2b2b2b", corner_radius=20, border_width=2, border_color="#333")
        self.input_container.grid(row=1, column=0, padx=50, pady=10, sticky="nsew")
        
        self.textbox = ctk.CTkTextbox(self.input_container, fg_color="transparent", font=("Inter", 15), border_width=0, corner_radius=0)
        self.textbox.pack(padx=30, pady=30, fill="both", expand=True)
        self.textbox.insert("1.0", "At TTS, we bridge the gap between human emotion and artificial speech. Experience the future of neural synthesis with our advanced local engine.")
        
        self.controls_panel = ctk.CTkFrame(self.main_content, fg_color="transparent")
        self.controls_panel.grid(row=2, column=0, padx=50, pady=(20, 50), sticky="ew")
        
        self.voice_select = ctk.CTkOptionMenu(self.controls_panel, values=self.standard_voice_names or ["Standard Voice"], width=220, corner_radius=10, fg_color="#333", button_color="#444", button_hover_color="#555")
        self.voice_select.pack(side="left", padx=(0, 20))
        
        self.gen_btn = ctk.CTkButton(self.controls_panel, text="SYNTHESIZE", font=("Inter", 14, "bold"), height=50, width=180, corner_radius=12, fg_color="#3498db", hover_color="#2980b9", command=self.run_synthesis)
        self.gen_btn.pack(side="left")
        
        self.play_btn = ctk.CTkButton(self.controls_panel, text="▶ PLAYBACK", font=("Inter", 14, "bold"), height=50, width=160, corner_radius=12, fg_color="#2ecc71", hover_color="#27ae60", state="disabled", command=self.audio_playback)
        self.play_btn.pack(side="right")
        
        self.status_line = ctk.CTkLabel(self.main_content, text="Ready for operation", font=("Inter", 12), text_color="#666")
        self.status_line.grid(row=3, column=0, pady=(0, 20))

    def sync_engine_state(self):
        mode = self.engine_mode.get()
        if mode == "Neural":
            self.voice_select.configure(state="disabled")
            self.status_line.configure(text="AI Neural Engine Active")
        else:
            self.voice_select.configure(state="normal")
            self.status_line.configure(text="Standard Fast Engine Active")

    def run_synthesis(self):
        if self.is_generating: return
        text = self.textbox.get("1.0", "end").strip()
        if not text: return
        
        self.is_generating = True
        self.gen_btn.configure(state="disabled", text="PROCESSING...")
        self.status_line.configure(text="Neural synthesis in progress...", text_color="#f1c40f")
        
        threading.Thread(target=self.work_synthesis, args=(text,)).start()

    def work_synthesis(self, text):
        try:
            mode = self.engine_mode.get()
            vol = self.vol_slider.get()
            rate_val = self.rate_slider.get()
            
            if pygame.mixer.get_init():
                pygame.mixer.music.unload()

            if mode == "Standard":
                self.standard_engine.setProperty('voice', next(v.id for v in self.standard_voices if v.name == self.voice_select.get()))
                self.standard_engine.setProperty('rate', int(rate_val * 200))
                self.standard_engine.setProperty('volume', vol)
                self.standard_engine.save_to_file(text, self.output_file)
                self.standard_engine.runAndWait()
            else:
                if not self.neural_voice: raise Exception("No model")
                
                # length_scale is inverse of speed
                l_scale = 1.0 / rate_val
                
                sr = self.neural_voice.config.sample_rate
                self.neural_voice.config.length_scale = l_scale
                
                with wave.open(self.output_file, "wb") as wav:
                    wav.setnchannels(1)
                    wav.setsampwidth(2)
                    wav.setframerate(sr)
                    
                    for chunk in self.neural_voice.synthesize(text):
                        if hasattr(chunk, "audio"):
                            wav.writeframes(chunk.audio)
                        elif hasattr(chunk, "audio_int16_bytes"):
                            wav.writeframes(chunk.audio_int16_bytes)
                        else:
                            wav.writeframes(chunk)

            if self.winfo_exists():
                self.after(0, lambda: self.end_synthesis(True))
        except Exception as e:
            err_msg = str(e)
            if self.winfo_exists():
                self.after(0, lambda em=err_msg: self.end_synthesis(False, em))

    def end_synthesis(self, ok, err=""):
        self.is_generating = False
        self.gen_btn.configure(state="normal", text="SYNTHESIZE")
        if ok:
            self.status_line.configure(text="Successfully exported to output.wav", text_color="#2ecc71")
            self.play_btn.configure(state="normal")
        else:
            self.status_line.configure(text=f"Engine Error: {err}", text_color="#e74c3c")

    def audio_playback(self):
        try:
            if not pygame.mixer.get_init(): pygame.mixer.init()
            pygame.mixer.music.load(self.output_file)
            pygame.mixer.music.set_volume(self.vol_slider.get())
            pygame.mixer.music.play()
            self.status_line.configure(text="Auralizing output...", text_color="#3498db")
        except:
            pass

if __name__ == "__main__":
    app = PremiumVoiceForge()
    app.mainloop()
