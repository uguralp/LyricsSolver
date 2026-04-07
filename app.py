import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinterdnd2 import TkinterDnD, DND_FILES
import whisper
import warnings
import os
import threading
import sys
import re
import json
import shutil
from mutagen import File as MutaFile

warnings.filterwarnings("ignore")

SETTINGS_FILE = "settings.json"

LANGUAGES = {
    "tr": {
        "title": "Lyrics Solver Pro",
        "home": "Ana Sayfa",
        "settings_btn": "⚙️ Ayarlar",
        "models": "Modeller",
        "file_select": "📥 Dosyayı Buraya Sürükle\nveya Tıkla ve Seç\n(.mp3, .wav)",
        "ai_model": "Yapay Zeka Modeli:",
        "audio_lang": "Müzik Dili:",
        "auto_detect": "Otomatik Algıla",
        "live_lyrics": "🎶 Canlı Sözler (Lyrics)",
        "bg_jobs": "⚙️ Loglar",
        "ready": "Hazır",
        "extract": "▶ ÇIKAR",
        "settings_title": "Ayarlar & Yüklü Modeller",
        "refresh": "Klasörü Yenile",
        "no_models": "Hiçbir model indirilmemiş.",
        "download": "İndir",
        "delete": "Sil",
        "downloaded": "İndirildi",
        "not_downloaded": "İndirilmedi",
        "theme": "Tema:",
        "lang": "Dil:",
        "dark": "Koyu",
        "light": "Açık",
        "warn_no_file": "Lütfen önce bir ses dosyası seçin veya sürükleyin!",
        "where_to_save": "Sözleri Nereye Kaydedelim?",
        "srt_file": "SRT Altyazı Dosyası",
        "txt_file": "Metin Dosyası",
        "preparing": "Model Hazırlanıyor...",
        "listening": "Dinleniyor (Live)...",
        "completed": "Tamamlandı!",
        "success": "Başarılı",
        "success_msg": "İşlem bitti! Sözler şuraya kaydedildi:\n{}",
        "error": "Hata!",
        "unknown": "Bilinmiyor",
        "downloading": "İndiriliyor..."
    },
    "en": {
        "title": "Lyrics Solver Pro",
        "home": "Home",
        "settings_btn": "⚙️ Settings",
        "models": "Models",
        "file_select": "📥 Drag & Drop File Here\nor Click to Browse\n(.mp3, .wav)",
        "ai_model": "AI Model:",
        "audio_lang": "Audio Lang:",
        "auto_detect": "Auto Detect",
        "live_lyrics": "🎶 Live Lyrics",
        "bg_jobs": "⚙️ Logs",
        "ready": "Ready",
        "extract": "▶ EXTRACT",
        "settings_title": "Settings & Downloaded Models",
        "refresh": "Refresh Folder",
        "no_models": "No models downloaded yet.",
        "download": "Download",
        "delete": "Delete",
        "downloaded": "Downloaded",
        "not_downloaded": "Not Downloaded",
        "theme": "Theme:",
        "lang": "Language:",
        "dark": "Dark",
        "light": "Light",
        "warn_no_file": "Please select or drop an audio file first!",
        "where_to_save": "Where to save lyrics?",
        "srt_file": "SRT Subtitle File",
        "txt_file": "Text File",
        "preparing": "Preparing Model...",
        "listening": "Listening (Live)...",
        "completed": "Completed!",
        "success": "Success",
        "success_msg": "Process finished! Lyrics saved to:\n{}",
        "error": "Error!",
        "unknown": "Unknown",
        "downloading": "Downloading..."
    }
}

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    return {"theme": "dark", "language": "tr"}

def save_settings(settings):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f)


class StdoutRedirector:
    def __init__(self, text_widget, progress_callback, total_duration, log_widget):
        self.text_widget = text_widget
        self.progress_callback = progress_callback
        self.total_duration = total_duration
        self.log_widget = log_widget
        self.pattern = re.compile(r"\[(\d{2}):(\d{2})\.\d{3} -->")
        
    def write(self, string):
        self.log_widget.after(0, self.append_log, string)
        
        match = self.pattern.search(string)
        if match and self.total_duration > 0:
            minutes = int(match.group(1))
            seconds = int(match.group(2))
            current_time = (minutes * 60) + seconds
            progress = min(current_time / self.total_duration, 1.0)
            self.progress_callback(progress)
            
            clean_text = re.sub(r"\[.*?\]\s*", "", string).strip()
            if clean_text:
                display_str = f"[{minutes:02d}:{seconds:02d}]  {clean_text}\n"
                self.text_widget.after(0, self.append_lyrics, display_str)
                
    def append_lyrics(self, string):
        self.text_widget.configure(state="normal")
        self.text_widget.insert(tk.END, string)
        self.text_widget.see(tk.END)
        self.text_widget.configure(state="disabled")
        
    def append_log(self, string):
        self.log_widget.configure(state="normal")
        self.log_widget.insert(tk.END, string)
        self.log_widget.see(tk.END)
        self.log_widget.configure(state="disabled")

    def flush(self): pass


class TkinterDnD_CTk(ctk.CTk, TkinterDnD.DnDWrapper):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.TkdndVersion = TkinterDnD._require(self)

class SpotifyLyricsApp(TkinterDnD_CTk):
    def __init__(self):
        super().__init__()
        
        self.settings = load_settings()
        
        # Spotify Color Palette
        self.bg_color = "#121212"
        self.panel_bg = "#181818"
        self.panel_light = "#282828"
        self.sp_green = "#1DB954"
        self.sp_green_hover = "#1ED760"
        self.text_main = "#FFFFFF"
        self.text_secondary = "#B3B3B3"

        ctk.set_appearance_mode("dark") 
        self.configure(fg_color=self.bg_color)
        
        self.geometry("1100x750")
        self.minsize(950, 650)
        
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        self.selected_file_path = None
        self.total_audio_length = 0
        self.cache_dir = os.path.join(os.path.expanduser("~"), ".cache", "whisper")
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir, exist_ok=True)
            
        self.model_var = ctk.StringVar(value="small")
        self.available_models = ["tiny", "base", "small", "medium", "large"]
        
        self.audio_lang_var = ctk.StringVar(value=self.t("auto_detect"))
        
        self.supported_langs = {
            "tr": {"tr": "Türkçe", "en": "Turkish"},
            "en": {"tr": "İngilizce", "en": "English"},
            "es": {"tr": "İspanyolca", "en": "Spanish"},
            "de": {"tr": "Almanca", "en": "German"},
            "fr": {"tr": "Fransızca", "en": "French"},
            "it": {"tr": "İtalyanca", "en": "Italian"},
            "ru": {"tr": "Rusça", "en": "Russian"},
            "ja": {"tr": "Japonca", "en": "Japanese"},
        }

        self.setup_ui()
        self.update_texts()
        self.update_cache_list()
        
    def t(self, key):
        lang = self.settings["language"]
        if lang not in LANGUAGES:
            lang = "en"
        return LANGUAGES[lang].get(key, key)

    def change_theme(self, choice):
        # We enforce dark mode for Spotify theme, but we keep setting for language combo 
        self.settings["theme"] = "dark"
        save_settings(self.settings)

    def change_language(self, choice):
        self.settings["language"] = "tr" if choice == "Türkçe" else "en"
        save_settings(self.settings)
        self.update_texts()
        self.update_cache_list()

    def update_texts(self):
        self.title(self.t("title"))
        self.logo_label.configure(text=f"🎵 {self.t('title')}")
        self.btn_home.configure(text=self.t("home"))
        self.btn_settings.configure(text=self.t("settings_btn"))
        
        if not self.selected_file_path:
            self.drop_zone.configure(text=self.t("file_select"))
            
        self.lbl_model_select.configure(text=self.t("ai_model"))
        self.lbl_audio_lang.configure(text=self.t("audio_lang"))
            
        self.lbl_lyrics_title.configure(text=self.t("live_lyrics"))
        self.lbl_log_title.configure(text=self.t("bg_jobs"))
        if self.lbl_status.cget("text") in ["Hazır", "Ready"]:
            self.lbl_status.configure(text=self.t("ready"))
        self.btn_run.configure(text=self.t("extract"))
        
        self.lbl_settings_title.configure(text=self.t("settings_title"))
        self.btn_refresh_cache.configure(text=self.t("refresh"))
        
        self.lbl_lang.configure(text=self.t("lang"))
        
        current_lang_opt = "Türkçe" if self.settings["language"] == "tr" else "English"
        self.combo_lang.set(current_lang_opt)

        lang = self.settings["language"]
        lang_values = [self.t("auto_detect")]
        for code, names in self.supported_langs.items():
            lang_values.append(names[lang])
            
        current_val = self.audio_lang_var.get()
        self.combo_audio_lang.configure(values=lang_values)
        if current_val not in lang_values:
            self.combo_audio_lang.set(self.t("auto_detect"))

    def setup_ui(self):
        # LEFT NAVIGATION PANEL (Spotify Style Sidebar)
        self.sidebar = ctk.CTkFrame(self, width=280, corner_radius=0, fg_color=self.bg_color)
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.sidebar.grid_rowconfigure(1, weight=1) # Spacer between top and bottom settings
        self.sidebar.pack_propagate(False)

        # Main Sidebar Content Wrapper
        self.nav_top = ctk.CTkFrame(self.sidebar, corner_radius=12, fg_color=self.panel_bg)
        self.nav_top.grid(row=0, column=0, sticky="nsew")
        self.nav_top.grid_columnconfigure(0, weight=1)

        self.logo_label = ctk.CTkLabel(self.nav_top, text="🎵 Lyrics Solver Pro", font=ctk.CTkFont(size=20, weight="bold"), text_color=self.text_main)
        self.logo_label.grid(row=0, column=0, padx=20, pady=25, sticky="w")
        
        self.btn_home = ctk.CTkButton(self.nav_top, text="Ana Sayfa", anchor="w", fg_color="transparent", text_color=self.text_secondary,
                                      hover_color=self.panel_light, height=40, font=ctk.CTkFont(weight="bold", size=14), command=self.show_home)
        self.btn_home.grid(row=1, column=0, padx=15, pady=5, sticky="ew")
        
        self.btn_settings = ctk.CTkButton(self.nav_top, text="⚙️ Ayarlar", anchor="w", fg_color="transparent", text_color=self.text_secondary,
                                          hover_color=self.panel_light, height=40, font=ctk.CTkFont(weight="bold", size=14), command=self.show_settings)
        self.btn_settings.grid(row=2, column=0, padx=15, pady=5, sticky="ew")

        # -- MAIN CONTAINER (Right Side) --
        self.main_container = ctk.CTkFrame(self, corner_radius=12, fg_color=self.panel_bg)
        self.main_container.grid(row=0, column=1, sticky="nsew", padx=(0, 10), pady=10)
        self.main_container.grid_rowconfigure(0, weight=1)
        self.main_container.grid_columnconfigure(0, weight=1)

        # -- HOME FRAME -- (Spotify Style Split: Left Controls, Right Content inside Main Container)
        self.home_frame = ctk.CTkFrame(self.main_container, corner_radius=0, fg_color="transparent")
        self.home_frame.grid_columnconfigure(0, weight=0, minsize=350) # Controls
        self.home_frame.grid_columnconfigure(1, weight=1) # Lyrics & Logs
        self.home_frame.grid_rowconfigure(0, weight=1)
        
        # Left Side of Home Frame - Operations Setup
        self.action_panel = ctk.CTkFrame(self.home_frame, fg_color="transparent")
        self.action_panel.grid(row=0, column=0, sticky="nsew", padx=25, pady=25)
        
        # Sürükle Bırak Bölgesi (Büyük Kutucuk)
        self.drop_zone = ctk.CTkButton(
            self.action_panel, 
            text="📥\n\nDosyayı Buraya Sürükle\nveya Tıkla ve Seç\n(.mp3, .wav)", 
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=self.panel_light, hover_color="#3E3E3E", 
            text_color=self.text_main,
            border_width=2, border_color="#535353",
            corner_radius=15, command=self.browse_file
        )
        self.drop_zone.pack(fill="x", ipady=40, pady=(10, 30))
        self.drop_zone.drop_target_register(DND_FILES)
        self.drop_zone.dnd_bind('<<Drop>>', self.drop_file)

        # Müzik Dili Seçeneği
        self.lbl_audio_lang = ctk.CTkLabel(self.action_panel, text="Müzik Dili:", text_color=self.text_main, font=ctk.CTkFont(weight="bold", size=13))
        self.lbl_audio_lang.pack(anchor="w", pady=(0, 5), padx=5)
        
        self.combo_audio_lang = ctk.CTkOptionMenu(
            self.action_panel, variable=self.audio_lang_var, 
            height=40, corner_radius=8,
            fg_color=self.panel_light, button_color=self.panel_light, 
            button_hover_color=self.sp_green, dropdown_fg_color=self.panel_light, dropdown_hover_color=self.sp_green,
            dropdown_font=ctk.CTkFont(size=14, weight="bold"), dropdown_text_color=self.text_main, text_color=self.text_main
        )
        self.combo_audio_lang.pack(fill="x", pady=(0, 20))

        # Model Seçeneği
        self.lbl_model_select = ctk.CTkLabel(self.action_panel, text="Yapay Zeka Modeli:", text_color=self.text_main, font=ctk.CTkFont(weight="bold", size=13))
        self.lbl_model_select.pack(anchor="w", pady=(0, 5), padx=5)
        
        self.combo_model = ctk.CTkOptionMenu(
            self.action_panel, values=self.available_models, variable=self.model_var, 
            height=40, corner_radius=8,
            fg_color=self.panel_light, button_color=self.panel_light, 
            button_hover_color=self.sp_green, dropdown_fg_color=self.panel_light, dropdown_hover_color=self.sp_green,
            dropdown_font=ctk.CTkFont(size=14, weight="bold"), dropdown_text_color=self.text_main, text_color=self.text_main
        )
        self.combo_model.pack(fill="x", pady=(0, 40))

        # Çıkar Butonu
        self.btn_run = ctk.CTkButton(
            self.action_panel, text="▶ ÇIKAR", 
            fg_color=self.sp_green, hover_color=self.sp_green_hover, 
            text_color="#000000", font=ctk.CTkFont(weight="bold", size=18), 
            height=55, corner_radius=30, command=self.start_process
        )
        self.btn_run.pack(fill="x", side="bottom")

        # Right Side of Home Frame - Content (Lyrics, Logs, Progress)
        self.content_panel = ctk.CTkFrame(self.home_frame, fg_color="transparent")
        self.content_panel.grid(row=0, column=1, sticky="nsew", padx=(0, 25), pady=25)
        self.content_panel.grid_rowconfigure(1, weight=5)
        self.content_panel.grid_rowconfigure(3, weight=2) 
        self.content_panel.grid_columnconfigure(0, weight=1)

        self.lbl_lyrics_title = ctk.CTkLabel(self.content_panel, text="🎶 Canlı Sözler (Lyrics)", text_color=self.text_main, font=ctk.CTkFont(size=18, weight="bold"))
        self.lbl_lyrics_title.grid(row=0, column=0, sticky="w", pady=(0, 10))
        
        self.textbox_lyrics = ctk.CTkTextbox(
            self.content_panel, font=ctk.CTkFont(size=20), spacing3=15, 
            fg_color=self.bg_color, text_color=self.text_main, 
            corner_radius=12, border_width=1, border_color=self.panel_light
        )
        self.textbox_lyrics.grid(row=1, column=0, sticky="nsew", pady=(0, 20))
        self.textbox_lyrics.configure(state="disabled")
        
        self.lbl_log_title = ctk.CTkLabel(self.content_panel, text="⚙️ Loglar", text_color=self.text_secondary, font=ctk.CTkFont(size=13, weight="bold"))
        self.lbl_log_title.grid(row=2, column=0, sticky="w", pady=(0, 5))

        self.textbox_log = ctk.CTkTextbox(
            self.content_panel, font=ctk.CTkFont(family="Consolas", size=12), 
            fg_color=self.bg_color, text_color=self.text_secondary, 
            corner_radius=12, border_width=1, border_color=self.panel_light
        )
        self.textbox_log.grid(row=3, column=0, sticky="nsew", pady=(0, 20))
        self.textbox_log.configure(state="disabled")
        
        # Progress Bar Area
        self.player_frame = ctk.CTkFrame(self.content_panel, height=80, fg_color=self.panel_light, corner_radius=12)
        self.player_frame.grid(row=4, column=0, sticky="ew")
        self.player_frame.pack_propagate(False)
        
        self.lbl_status = ctk.CTkLabel(self.player_frame, text="Hazır", width=120, text_color=self.text_main, font=ctk.CTkFont(weight="bold", size=14))
        self.lbl_status.pack(side="left", padx=(20, 10), pady=10)

        self.progress_bar = ctk.CTkProgressBar(self.player_frame, height=12, corner_radius=6, progress_color=self.sp_green, fg_color="#535353")
        self.progress_bar.set(0)
        self.progress_bar.pack(side="left", fill="x", expand=True, padx=20, pady=10)
        
        self.lbl_percent = ctk.CTkLabel(self.player_frame, text="0%", text_color=self.text_secondary, font=ctk.CTkFont(weight="bold", size=14))
        self.lbl_percent.pack(side="left", padx=(5, 20), pady=10)

        # --- AYARLAR EKRANI ---
        self.settings_frame = ctk.CTkFrame(self.main_container, corner_radius=0, fg_color="transparent")
        self.settings_frame.grid_columnconfigure(0, weight=1)
        self.settings_frame.grid_rowconfigure(2, weight=1)
        
        top_settings_bar = ctk.CTkFrame(self.settings_frame, fg_color="transparent")
        top_settings_bar.grid(row=0, column=0, sticky="ew", padx=30, pady=25)
        top_settings_bar.grid_columnconfigure(0, weight=1)
        
        self.lbl_settings_title = ctk.CTkLabel(top_settings_bar, text="Ayarlar & Yüklü Modeller", text_color=self.text_main, font=ctk.CTkFont(size=28, weight="bold"))
        self.lbl_settings_title.grid(row=0, column=0, sticky="w")
        
        self.btn_refresh_cache = ctk.CTkButton(top_settings_bar, text="Klasörü Yenile", command=self.update_cache_list, height=40, corner_radius=20, fg_color=self.panel_light, hover_color="#3E3E3E")
        self.btn_refresh_cache.grid(row=0, column=1, sticky="e", padx=(10, 0))
        
        pref_frame = ctk.CTkFrame(self.settings_frame, corner_radius=12, fg_color=self.panel_light)
        pref_frame.grid(row=1, column=0, sticky="ew", padx=30, pady=(0, 25))
        
        self.lbl_lang = ctk.CTkLabel(pref_frame, text="Dil / Language:", text_color=self.text_main, font=ctk.CTkFont(weight="bold", size=15))
        self.lbl_lang.pack(side="left", padx=(30, 15), pady=25)
        self.combo_lang = ctk.CTkOptionMenu(pref_frame, values=["Türkçe", "English"], command=self.change_language, corner_radius=8, height=40, fg_color=self.bg_color, button_color=self.bg_color, button_hover_color=self.sp_green, dropdown_fg_color=self.bg_color, dropdown_hover_color=self.sp_green, dropdown_font=ctk.CTkFont(size=14, weight="bold"), text_color=self.text_main, dropdown_text_color=self.text_main)
        self.combo_lang.pack(side="left", padx=15, pady=25)

        self.models_scroll = ctk.CTkScrollableFrame(self.settings_frame, corner_radius=12, fg_color=self.bg_color)
        self.models_scroll.grid(row=2, column=0, sticky="nsew", padx=30, pady=(0, 30))
        self.models_scroll.grid_columnconfigure(1, weight=1)

        self.model_rows = []

        self.show_home()

    def show_home(self):
        self.btn_home.configure(text_color=self.text_main, fg_color=self.panel_light)
        self.btn_settings.configure(text_color=self.text_secondary, fg_color="transparent")
        self.settings_frame.grid_forget()
        self.home_frame.grid(row=0, column=0, sticky="nsew")

    def show_settings(self):
        self.btn_settings.configure(text_color=self.text_main, fg_color=self.panel_light)
        self.btn_home.configure(text_color=self.text_secondary, fg_color="transparent")
        self.home_frame.grid_forget()
        self.settings_frame.grid(row=0, column=0, sticky="nsew")
        self.update_cache_list()
        
    def _is_downloaded(self, m_name):
        if not os.path.exists(self.cache_dir): return False
        for f in os.listdir(self.cache_dir):
            if f.endswith(".pt") and f.startswith(m_name):
                return True
        return False

    def get_model_path(self, m_name):
        if not os.path.exists(self.cache_dir): return None
        for f in os.listdir(self.cache_dir):
            if f.endswith(".pt") and f.startswith(m_name):
                return os.path.join(self.cache_dir, f)
        return None

    def delete_model(self, m_name):
        p = self.get_model_path(m_name)
        if p and os.path.exists(p):
            try:
                os.remove(p)
            except:
                pass
        self.update_cache_list()

    def download_model(self, m_name):
        def _dl():
            try:
                whisper.load_model(m_name, device="cpu") 
            except:
                pass
            self.after(0, self.update_cache_list)
        
        for w in self.model_rows:
            if w['name'] == m_name:
                w['status_lbl'].configure(text=self.t("downloading"), text_color="orange")
                w['action_btn'].configure(state="disabled")
                break
                
        threading.Thread(target=_dl, daemon=True).start()

    def update_cache_list(self):
        for widget in self.models_scroll.winfo_children():
            widget.destroy()
        self.model_rows.clear()
        
        for i, m_name in enumerate(self.available_models):
            is_dl = self._is_downloaded(m_name)
            
            row_frame = ctk.CTkFrame(self.models_scroll, fg_color=self.panel_light, corner_radius=10)
            row_frame.grid(row=i, column=0, sticky="ew", pady=10, padx=15)
            row_frame.grid_columnconfigure(1, weight=1)
            
            lbl_name = ctk.CTkLabel(row_frame, text=f"🤖 Model: {m_name.upper()}", text_color=self.text_main, font=ctk.CTkFont(weight="bold", size=15))
            lbl_name.grid(row=0, column=0, padx=30, pady=20, sticky="w")
            
            status_text = self.t("downloaded") if is_dl else self.t("not_downloaded")
            status_color = self.sp_green if is_dl else self.text_secondary
            lbl_status = ctk.CTkLabel(row_frame, text=status_text, text_color=status_color, font=ctk.CTkFont(weight="bold", size=14))
            lbl_status.grid(row=0, column=1, padx=20, pady=20)
            
            if is_dl:
                btn_action = ctk.CTkButton(row_frame, text=self.t("delete"), fg_color="transparent", border_width=1, border_color=self.text_secondary, hover_color="#E74C3C", width=100, height=35, corner_radius=20, font=ctk.CTkFont(weight="bold"),
                                           command=lambda m=m_name: self.delete_model(m))
            else:
                btn_action = ctk.CTkButton(row_frame, text=self.t("download"), fg_color="transparent", border_width=1, border_color=self.text_main, hover_color=self.panel_light, width=100, height=35, corner_radius=20, font=ctk.CTkFont(weight="bold"),
                                           command=lambda m=m_name: self.download_model(m))
                
            btn_action.grid(row=0, column=2, padx=30, pady=20, sticky="e")
            
            self.model_rows.append({
                'name': m_name, 
                'status_lbl': lbl_status, 
                'action_btn': btn_action
            })

    def drop_file(self, event):
        file_path = event.data
        if file_path.startswith('{') and file_path.endswith('}'):
            file_path = file_path[1:-1]
        
        if file_path.lower().endswith(('.mp3', '.wav', '.flac', '.m4a')):
            self.handle_selected_file(file_path)
            
    def browse_file(self):
        filetypes = (("Audio Files", "*.mp3 *.wav *.flac *.m4a"),)
        filename = filedialog.askopenfilename(title=self.t("file_select").replace('\n', ' '), filetypes=filetypes)
        if filename:
            self.handle_selected_file(filename)
            
    def handle_selected_file(self, filename):
        self.selected_file_path = filename
        try:
            audio = MutaFile(filename)
            self.total_audio_length = audio.info.length if audio else 0
            mins = int(self.total_audio_length // 60)
            secs = int(self.total_audio_length % 60)
            duration_str = f"{mins:02d}:{secs:02d}"
        except:
            self.total_audio_length = 0
            duration_str = self.t("unknown")
            
        base_name = os.path.basename(filename)
        if len(base_name) > 30:
            base_name = base_name[:27] + "..."
            
        self.drop_zone.configure(
            text=f"🎵\n\n{base_name}\n({duration_str})", 
            fg_color=self.panel_light, hover_color="#3E3E3E",
            text_color=self.sp_green, border_color=self.sp_green
        )
        self.btn_run.configure(state="normal")

    def update_progress(self, percent):
        self.progress_bar.set(percent)
        self.lbl_percent.configure(text=f"{int(percent * 100)}%")

    def start_process(self):
        if not self.selected_file_path:
            messagebox.showwarning(self.t("error"), self.t("warn_no_file"))
            return
            
        base_name = os.path.basename(self.selected_file_path)
        base_no_ext, _ = os.path.splitext(base_name)
        
        self.save_destination = filedialog.asksaveasfilename(
            title=self.t("where_to_save"),
            initialfile=f"{base_no_ext}.srt",
            defaultextension=".srt",
            filetypes=[(self.t("srt_file"), "*.srt"), (self.t("txt_file"), "*.txt")]
        )
        
        if not self.save_destination:
            return
            
        self.btn_run.configure(state="disabled")
        self.drop_zone.configure(state="disabled")
        self.progress_bar.set(0)
        self.lbl_percent.configure(text="0%")
        
        self.textbox_lyrics.configure(state="normal")
        self.textbox_lyrics.delete("0.0", tk.END)
        self.textbox_lyrics.configure(state="disabled")
        
        self.textbox_log.configure(state="normal")
        self.textbox_log.delete("0.0", tk.END)
        self.textbox_log.configure(state="disabled")
        
        threading.Thread(target=self.run_whisper_task, daemon=True).start()

    def run_whisper_task(self):
        original_stdout = sys.stdout
        try:
            self.lbl_status.configure(text=self.t("preparing"))
            model_size = self.model_var.get()
            
            selected_lang_str = self.audio_lang_var.get()
            whisper_lang = None
            lang = self.settings["language"]
            
            if selected_lang_str != self.t("auto_detect"):
                for code, names in self.supported_langs.items():
                    if names[lang] == selected_lang_str:
                        whisper_lang = code
                        break
            
            redirector = StdoutRedirector(self.textbox_lyrics, self.update_progress, self.total_audio_length, self.textbox_log)
            sys.stdout = redirector

            model = whisper.load_model(model_size)
            self.lbl_status.configure(text=self.t("listening"))
            
            transcribe_kwargs = {
                "audio": self.selected_file_path,
                "verbose": True,
                "condition_on_previous_text": False,
                "no_speech_threshold": 0.6,
                "logprob_threshold": -1.0
            }
            if whisper_lang:
                transcribe_kwargs["language"] = whisper_lang
                
            result = model.transcribe(**transcribe_kwargs)

            self.update_progress(1.0)
            self.lbl_status.configure(text=self.t("completed"))
            
            with open(self.save_destination, "w", encoding="utf-8") as f:
                if self.save_destination.endswith(".txt"):
                    f.write(result['text'].strip())
                else:
                    for i, seg in enumerate(result['segments'], 1):
                        s, e = seg['start'], seg['end']
                        h_s, m_s, s_s = int(s//3600), int((s%3600)//60), s%60
                        h_e, m_e, s_e = int(e//3600), int((e%3600)//60), e%60
                        f.write(f"{i}\n{h_s:02d}:{m_s:02d}:{s_s:06.3f} --> {h_e:02d}:{m_e:02d}:{s_e:06.3f}\n{seg['text'].strip()}\n\n".replace(".", ","))

            sys.stdout = original_stdout
            messagebox.showinfo(self.t("success"), self.t("success_msg").format(self.save_destination))

        except Exception as e:
            sys.stdout = original_stdout
            self.lbl_status.configure(text=self.t("error"))
            messagebox.showerror(self.t("error"), str(e))
        finally:
            sys.stdout = original_stdout 
            self.btn_run.configure(state="normal")
            self.drop_zone.configure(state="normal")
            self.update_cache_list()

if __name__ == "__main__":
    app = SpotifyLyricsApp()
    app.mainloop()
