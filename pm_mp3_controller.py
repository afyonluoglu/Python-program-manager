# -*- coding: utf-8 -*-

import tkinter as tk


class MP3Controller:
    """MP3 çalma kontrollerini ve arayüz durum döngüsünü yöneten kontrolör sınıfı."""

    def __init__(self, app):
        self.app = app
        self._programmatic_scale_update = False
        self._mp3_after_id = None
        self._user_is_seeking_mp3 = False
        self._mp3_polling_active = False

    def _format_time(self, seconds):
        """Saniyeyi MM:SS formatına çevirir."""
        if seconds is None or seconds < 0:
            return "00:00"
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes:02d}:{secs:02d}"

    def show_mp3_controls(self, duration_sec, filename):
        """MP3 kontrol elemanlarını gösterir ve ayarlar."""
        self.app.status_label.pack_forget() # Varsayılan durum etiketini gizle
        self.app.mp3_controls_frame.pack(side=tk.LEFT, padx=(5,0), pady=2, fill=tk.X, expand=True)

        self.app.mp3_seek_scale.config(to=duration_sec if duration_sec > 0 else 100.0) # to=0 hata verir
        self.app.mp3_seek_scale.set(0)
        
        formatted_duration = self._format_time(duration_sec if duration_sec > 0 else 0)
        self.app.mp3_time_label.config(text=f"00:00 / {formatted_duration}")
        
        # Dosya adını kısaltarak göster (çok uzunsa)
        max_len = 20
        display_filename = (filename[:max_len-3] + "...") if len(filename) > max_len else filename
        self.app.mp3_current_file_label.config(text=f"Çalınıyor: {display_filename}")

        self.update_mp3_play_pause_button_state(paused=False)
        self._start_mp3_polling()

    def hide_mp3_controls(self):
        """MP3 kontrol elemanlarını gizler."""
        self._stop_mp3_polling()
        self.app.mp3_controls_frame.pack_forget()
        self.app.status_label.config(text="Hazır.") # Durum etiketini varsayılana döndür
        self.app.status_label.pack(side=tk.LEFT, padx=(5,0), pady=2) # Varsayılanı tekrar göster
        self.app.mp3_current_file_label.config(text="")

    def update_mp3_play_pause_button_state(self, paused):
        """Oynat/Duraklat butonunun ikonunu ve metnini günceller."""
        if paused:
            self.app.mp3_play_pause_button.config(image=self.app.play_button_icon)
        else:
            self.app.mp3_play_pause_button.config(image=self.app.pause_button_icon)

    def on_mp3_play_pause(self):
        self.app.execution_manager.toggle_mp3_play_pause()

    def on_mp3_stop(self):
        self.app.execution_manager.stop_mp3() # Bu metod hide_mp3_controls'ü çağıracak

    def on_mp3_seek_start(self, event=None):
        self._user_is_seeking_mp3 = True

    def on_mp3_seek_end(self, event=None):
        if self._user_is_seeking_mp3:
            seek_seconds = float(self.app.mp3_seek_scale.get())
            self.app.execution_manager.seek_mp3(seek_seconds)

            # Kullanıcı fareyi bıraktığında kaydırma çubuğunu hemen istenen konuma ayarla.
            # Bu, polling'in eski bir değeri göstermesini engeller.
            self._programmatic_scale_update = True # Kendi command'ının gereksiz tetiklenmesini engelle
            self.app.mp3_seek_scale.set(seek_seconds)
            self._programmatic_scale_update = False

            # Kullanıcı seek yaptıktan sonra zaman etiketini hemen güncelle
            duration = self.app.execution_manager.mp3_duration_sec
            self.app.mp3_time_label.config(text=f"{self._format_time(seek_seconds)} / {self._format_time(duration if duration > 0 else 0)}")
        self._user_is_seeking_mp3 = False

    def on_mp3_seek_user_initiated(self, value_str):
        """Scale komutu, sadece kullanıcı sürüklerken değil, set() ile de tetiklenir.
           Gerçek seek işlemini ButtonRelease-1'de yapacağız. Bu fonksiyon sadece
           sürükleme sırasında zaman etiketini güncelleyebilir."""
        if self._user_is_seeking_mp3: # Sadece kullanıcı aktif olarak sürüklerken
            current_seek_val = float(value_str)
            duration = self.app.execution_manager.mp3_duration_sec
            self.app.mp3_time_label.config(text=f"{self._format_time(current_seek_val)} / {self._format_time(duration if duration > 0 else 0)}")

    def _start_mp3_polling(self):
        self._stop_mp3_polling() # Önceki bir polling varsa durdur
        self._mp3_polling_active = True
        self._poll_mp3_status()

    def _stop_mp3_polling(self):
        self._mp3_polling_active = False
        if self._mp3_after_id:
            self.app.after_cancel(self._mp3_after_id)
            self._mp3_after_id = None

    def _poll_mp3_status(self):
        if not self._mp3_polling_active or not self.app.execution_manager.is_mp3_playing:
            self.hide_mp3_controls() # Eğer çalma durumu değiştiyse kontrolleri gizle
            return

        # Get current time from player AFTER checking if it's active and playing
        current_time_sec = self.app.execution_manager.get_mp3_current_time_sec()
        duration_sec = self.app.execution_manager.mp3_duration_sec
        is_player_paused = self.app.execution_manager.is_mp3_paused # Check if player is in paused state

        if not self._user_is_seeking_mp3: # Kullanıcı aktif olarak sürüklemiyorsa
            if is_player_paused:
                current_scale_val = float(self.app.mp3_seek_scale.get()) # Read the current visual position of the scale
                self.app.mp3_time_label.config(text=f"{self._format_time(current_scale_val)} / {self._format_time(duration_sec if duration_sec > 0 else 0)}")
            else:
                self._programmatic_scale_update = True
                self.app.mp3_seek_scale.set(current_time_sec)
                self._programmatic_scale_update = False
                self.app.mp3_time_label.config(text=f"{self._format_time(current_time_sec)} / {self._format_time(duration_sec if duration_sec > 0 else 0)}")

        # Check if music has finished playing
        if not self.app.execution_manager.is_mp3_still_busy() and not is_player_paused:
            self.app.execution_manager.stop_mp3()
        else:
            self._mp3_after_id = self.app.after(250, self._poll_mp3_status)

