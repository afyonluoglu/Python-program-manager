# -*- coding: utf-8 -*-

# --- Gerekli Kütüphaneler ---

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog, colorchooser
import os
import subprocess
import platform
import json
from datetime import datetime
import sys

# Yerel modüllerden importlar
from pm_utils import DB_NAME, DEFAULT_DARK_THEME_COLORS, ICON_FOLDER, ICON_PYTHON_FILE, ICON_COMPRESS, ICON_EXECUTABLE, ICON_UNKNOWN, ICON_DATABASE_FILE, ICON_ARROW_UP, ICON_ARROW_DOWN, BACKUP_FOLDER_BASENAME, ICON_MP3_FILE, ICON_PLAY_BUTTON, ICON_PAUSE_BUTTON, ICON_STOP_BUTTON
from pm_db_manager import DatabaseManager
from pm_ui_dialogs import SearchResultsWindow, WordSearchResultsWindow
from pm_favorites_manager import FavoritesManager
from pm_theme_manager import ThemeManager
from pm_history_manager import HistoryManager
from pm_file_browser import FileBrowser
from pm_search_manager import SearchManager
from pm_action_manager import ActionManager
from pm_icon_loader import load_all_icons
from pm_ui_manager import UIManager
from pm_execution_manager import ExecutionManager
from pm_python_analyzer import PythonAnalyzer, DependencyAnalyzer
import pm_operations as operations
from pm_exclusion_utils import ExclusionManager
from pm_metod_analiz import MethodAnalyzer
from pm_python_editor import PythonEditor
from pm_custom_widgets import ColoredContextMenu

# Yeni alt modüller (Modüler refactoring)
from pm_mp3_controller import MP3Controller
import pm_context_menus
import pm_aux_dialogs


# --- Ana Uygulama Sınıfı ---
class App(tk.Tk):
    """Python Program Yöneticisi ana uygulama sınıfı.
    
    Bu sınıf, uygulamanın ana penceresini ve tüm yönetici bileşenlerini
    koordine eder. Dosya tarayıcı, Python editörü, arama, favoriler,
    tema yönetimi ve çalıştırma geçmişi gibi özellikleri içerir.
    
    Attributes:
        base_path: Uygulamanın çalıştığı temel dizin.
        db: Veritabanı yöneticisi (DatabaseManager).
        style: ttk stil nesnesi.
        file_browser: Dosya tarayıcı yöneticisi.
        search_manager: Arama yöneticisi.
        favorites_manager: Favoriler yöneticisi.
        theme_manager: Tema yöneticisi.
        history_manager: Geçmiş yöneticisi.
        execution_manager: Çalıştırma yöneticisi.
        python_analyzer: Python analiz yöneticisi.
        mp3_controller: MP3 kontrolörü (MP3Controller).
        
    Example:
        >>> app = App()
        >>> app.mainloop()
    """
    def __init__(self):
        """App sınıfını başlatır ve tüm bileşenleri yükler."""
        super().__init__()
        self.title("Python Program Yöneticisi")
        self.geometry("900x650")

        # Uygulamanın çalıştığı temel dizini belirle
        if getattr(sys, 'frozen', False):
            self.base_path = os.path.dirname(sys.executable)
        else:
            self.base_path = os.path.dirname(os.path.abspath(__file__))
        
        # --- İkonları Yükle (icon_loader.py üzerinden) ---
        loaded_icons = load_all_icons(self.base_path)
        self.folder_icon = loaded_icons.get("folder")
        self.file_icon = loaded_icons.get("file")
        self.zip_icon = loaded_icons.get("zip")
        self.exe_icon = loaded_icons.get("exe")
        self.db_icon = loaded_icons.get("db")
        self.unknown_icon = loaded_icons.get("unknown")
        self.arrow_up_icon = loaded_icons.get("arrow_up")
        self.arrow_down_icon = loaded_icons.get("arrow_down")
        self.mp3_icon = loaded_icons.get("mp3")
        self.play_button_icon = loaded_icons.get("play_btn")
        self.pause_button_icon = loaded_icons.get("pause_btn")
        self.stop_button_icon = loaded_icons.get("stop_btn")

        self.db_path = os.path.join(self.base_path, DB_NAME)
        temp_db_check = DatabaseManager(self.db_path)
        if temp_db_check.get_setting("favorites_panel_visible") is None:
            temp_db_check.set_setting("favorites_panel_visible", "0")
        temp_db_check._close()
        self.db = DatabaseManager(self.db_path)

        self.style = ttk.Style(self)
        available_themes = self.style.theme_names()
        preferred_themes = ['vista', 'xpnative', 'clam', 'alt', 'default']
        chosen_theme = None
        for theme in preferred_themes:
            if theme in available_themes:
                chosen_theme = theme
                break
        if not chosen_theme and available_themes:
            chosen_theme = available_themes[0]

        if chosen_theme:
            try:
                self.style.theme_use(chosen_theme)
                self.db.set_setting("chosen_theme", chosen_theme)
            except tk.TclError:
                print(f"❗ {chosen_theme} teması yüklenemedi, varsayılan kullanılıyor.")
        else:
            print("❗ Kullanılabilir ttk teması bulunamadı.")

        style_font = ("Segoe UI", 10)
        self.style.configure("Treeview", rowheight=25, font=style_font)
        self.style.configure("Treeview.Heading", font=(style_font[0], style_font[1], 'bold'))

        # Son seçilen klasörü yükle
        self.current_folder = self.db.get_setting("last_folder")

        # Favorites Panel related
        self.favorites_pane = None
        self.favorites_list_treeview = None

        # --- Manager Sınıflarının Örnekleri ---
        self.favorites_manager = FavoritesManager(self)
        self.theme_manager = ThemeManager(self)
        self.history_manager = HistoryManager(self)
        self.search_manager = SearchManager(self)
        self.file_browser = FileBrowser(self)
        self.action_manager = ActionManager(self)
        self.ui_manager = UIManager(self)
        self.execution_manager = ExecutionManager(self)
        self.python_analyzer = PythonAnalyzer(self)
        self.dependency_analyzer = DependencyAnalyzer()
        self.mp3_controller = MP3Controller(self)

        self.ui_manager._setup_ui()
        self.file_browser.setup_file_list_colors()
        self.ui_manager._setup_menus()
        
        # Dosya listesi sıralama durumu
        self.file_list_sort_column = None
        self.file_list_sort_order_asc = True

        # MP3 kontrol bayrakları (MP3Controller tarafından da yönetilir)
        self._programmatic_scale_update = False
        self._mp3_after_id = None

        self.theme_manager.apply_custom_theme()

        self.currently_displayed_folder_in_file_list = None
        
        # Başlangıçta klasör ağacını doldur
        if self.current_folder and os.path.isdir(self.current_folder):
            self.file_browser.populate_tree(self.current_folder)
        else:
            self.current_folder = None

        # Olayları bağla
        self.dir_tree.bind("<<TreeviewSelect>>", self.file_browser.on_tree_select)
        self.file_list.bind("<Double-1>", self.on_file_double_click)
        self.dir_tree.bind("<<TreeviewOpen>>", self.file_browser.on_node_expand)
        self.file_list.bind("<Button-3>", self.show_file_context_menu)
        self.file_list.bind("<Delete>", self.file_browser.on_file_delete_key)
        self.dir_tree.bind("<Button-3>", self.show_dir_context_menu)
        
        self.favorites_list_treeview.bind("<Double-1>", self.favorites_manager._on_favorite_double_click)
        self.favorites_list_treeview.bind("<Button-3>", self.favorites_manager._show_favorites_context_menu)
        self.favorites_list_treeview.bind("<<TreeviewSelect>>", self._on_favorite_click)

        self.file_list.bind("<Button-2>", self.show_file_context_menu)

        # Pencere kapatıldığında veritabanı bağlantısını kapat
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        self._bind_global_shortcuts()

        # Ana pencere geometrisini yükle veya ortala
        self.load_or_center_window("main", self, 900, 650)
        self.after_idle(self._update_file_list_header_indicators)

    def _bind_global_shortcuts(self):
        """Uygulama geneli klavye kısayollarını bağlar."""
        def main_window_only(callback):
            def wrapper(event):
                widget = event.widget
                try:
                    top_window = widget.winfo_toplevel()
                    if top_window == self:
                        return callback(event)
                    else:
                        return None
                except Exception as e:
                    print(f"[DEBUG] Global shortcut wrapper hatası: {e}")
                    return None
            return wrapper
        
        self.bind_all("<Control-d>", main_window_only(lambda event: self.search_manager.prompt_search()))
        self.bind_all("<Control-f>", main_window_only(lambda event: self.search_manager.prompt_word_search())) 
        self.bind_all("<Control-o>", main_window_only(lambda event: self.file_browser.select_folder()))
        self.bind_all("<Control-q>", lambda event: self.on_closing())
        self.bind_all("<Control-p>", main_window_only(lambda event: self.open_window_settings_dialog()))
        self.bind_all("<Control-b>", main_window_only(lambda event: self.favorites_manager._toggle_favorites_panel()))
        self.bind_all("<Control-h>", main_window_only(lambda event: self.history_manager.show_history()))
        self.bind_all("<Control-t>", main_window_only(lambda event: self.theme_manager.manage_themes()))
        self.bind_all("<F1>", lambda event: self.show_help())

        self.after_idle(lambda: self._apply_saved_sash_position(manage_visibility=True))

    def _on_favorite_click(self, event):
        selected_item_id = self.favorites_list_treeview.focus()
        if not selected_item_id:
            return
        item_data = self.favorites_list_treeview.item(selected_item_id)
        file_path = item_data["values"][0]
        self.status_label.config(text=f"Favori: {file_path}")

    def load_or_center_window(self, window_key, window_obj, default_width, default_height):
        """Loads saved geometry or centers the window."""
        saved_geom = self.db.get_window_geometry(window_key)
        if saved_geom:
            try:
                window_obj.update_idletasks()
                window_obj.geometry(saved_geom)
            except Exception as e:
                error_msg = f"'{window_key}' penceresi için kaydedilmiş konum/boyut bilgisi ({saved_geom}) uygulanamadı:\n{e}\n\nBu pencere için ayarlar sıfırlanacak ve varsayılan konumda açılacaktır."
                messagebox.showwarning("Pencere Konum Hatası", error_msg, parent=self)
                try:
                    self.db.delete_window_geometry(window_key)
                except Exception as db_err:
                    print(f"❗ HATA: Sorunlu geometri kaydı ({window_key}) silinirken veritabanı hatası: {db_err}")
                self.center_window(window_obj, default_width, default_height)
        else:
            self.center_window(window_obj, default_width, default_height)

    def center_window(self, window, width=None, height=None):
        """Bir Toplevel penceresini ekranın ortasına yerleştirir."""
        window.update_idletasks()
        w = width or window.winfo_width()
        h = height or window.winfo_height()
        ws = window.winfo_screenwidth()
        hs = window.winfo_screenheight()
        x = (ws/2) - (w/2)
        y = (hs/2) - (h/2)
        window.geometry('%dx%d+%d+%d' % (w, h, x, y))
        window.deiconify()

    def on_closing(self):
        """Pencere kapatılırken yapılacaklar."""
        geom = self.winfo_geometry()
        self.db.save_window_geometry("main", geom)

        if hasattr(self, 'file_list') and self.file_list.winfo_exists() and \
           hasattr(self, 'currently_displayed_folder_in_file_list') and \
           self.currently_displayed_folder_in_file_list and \
           os.path.isdir(self.currently_displayed_folder_in_file_list):
            try:
                current_col_widths = {
                    "#0": self.file_list.column("#0", "width"),
                    "description": self.file_list.column("description", "width"),
                    "date_modified": self.file_list.column("date_modified", "width")
                }

                abs_current_displayed_path = os.path.abspath(self.currently_displayed_folder_in_file_list)
                abs_backup_dir_path = os.path.abspath(os.path.join(self.base_path, BACKUP_FOLDER_BASENAME))
                is_backup_folder_displayed = os.path.normcase(abs_current_displayed_path) == os.path.normcase(abs_backup_dir_path)

                setting_key_to_save = "backup_list_column_widths" if is_backup_folder_displayed else "file_list_column_widths"
                self.db.set_setting(setting_key_to_save, json.dumps(current_col_widths))
            except Exception as e:
                print(f"❗ HATA: Dosya listesi sütun genişlikleri kaydedilemedi: {e}")
        else:
            print("🔸 BİLGİ: Geçerli bir klasör dosya listesinde görüntülenmediği veya file_list widget'ı mevcut olmadığı için sütun genişlikleri kaydedilmedi.")

        sash_info_to_save = None
        fav_panel_is_visible_db_val = "0"

        if hasattr(self, 'paned_window') and self.paned_window is not None:
            try:
                if self.paned_window.winfo_exists():
                    try:
                        current_panes_from_widget = self.paned_window.panes()
                        if self.favorites_pane and self.favorites_pane.winfo_exists():
                            if str(self.favorites_pane) in current_panes_from_widget:
                                fav_panel_is_visible_db_val = "1"
                    except (tk.TclError, AttributeError) as e_panes_check:
                        print(f"❗ UYARI: Kapatma sırasında PanedWindow.panes() ile favori görünürlüğü kontrol edilirken hata: {type(e_panes_check).__name__} - {e_panes_check}")

                    sash_data = {}
                    try:
                        sash_data["pos0"] = str(self.paned_window.sashpos(0))
                        if fav_panel_is_visible_db_val == "1":
                            try:
                                sash_data["pos1"] = str(self.paned_window.sashpos(1))
                            except (tk.TclError, AttributeError, IndexError) as e_sashpos1:
                                print(f"❗ UYARI: Kapatma sırasında PanedWindow.sashpos(1) hatası: {type(e_sashpos1).__name__} - {e_sashpos1}")
                        if sash_data:
                            sash_info_to_save = json.dumps(sash_data)
                    except (tk.TclError, AttributeError, IndexError) as e_sashpos0:
                        print(f"❗ UYARI: Kapatma sırasında PanedWindow.sashpos(0) hatası: {type(e_sashpos0).__name__} - {e_sashpos0}")
                        sash_info_to_save = None
                else:
                    print("❗ UYARI: Kapatma sırasında PanedWindow.winfo_exists() false döndü. Konum ve görünürlük kaydedilemiyor.")
            except tk.TclError as e_winfo_exists_tcl:
                print(f"❗ UYARI: Kapatma sırasında PanedWindow.winfo_exists() TclError verdi: {e_winfo_exists_tcl}. Konum ve görünürlük kaydedilemiyor.")
            except Exception as e_pw_general_processing:
                print(f"❗ HATA: PanedWindow bilgileri işlenirken genel iç hata: {type(e_pw_general_processing).__name__} - {e_pw_general_processing}")
                sash_info_to_save = None
        else:
            print("❗ UYARI: self.paned_window tanımlı değil veya None. Konum ve favori görünürlüğü kaydedilemiyor.")

        if sash_info_to_save:
            self.db.set_setting("main_paned_window_sashes", sash_info_to_save)
        else:
            print("🔸 BİLGİ: PanedWindow bölme konumları bu oturum için kaydedilemedi veya alınamadı.")

        self.db.set_setting("favorites_panel_visible", fav_panel_is_visible_db_val)

        if hasattr(self, 'db') and self.db:
            self.db._close()
        self.destroy()

    def _apply_saved_sash_position(self, manage_visibility=True):
        """Kaydedilmiş PanedWindow splitter konumunu uygular."""
        pm_aux_dialogs.apply_saved_sash_position(self, manage_visibility)

    def _apply_sash_positions_after_delay(self, sash_info):
        """Kısa bir gecikmeden sonra sash pozisyonlarını uygular."""
        pm_aux_dialogs.apply_sash_positions_after_delay(self, sash_info)

    def select_folder(self):
        """Kullanıcının yeni bir ana klasör seçmesini sağlar."""
        initial_dir = self.current_folder or os.path.expanduser("~")
        new_folder = filedialog.askdirectory(
            title="Python Dosyalarının Bulunduğu Ana Klasörü Seçin", initialdir=initial_dir, parent=self)
        if new_folder:
            self.file_browser.select_folder()

    def on_file_double_click(self, event):
        """Dosya listesindeki bir öğeye çift tıklandığında dosyayı çalıştırır."""
        selected_item = self.file_list.focus()
        if not selected_item:
            return

        try:
            item_tags = self.file_list.item(selected_item, "tags")
            file_path = self.file_list.item(selected_item, "values")[2]

            if "zip_file" in item_tags:
                self.file_browser.show_zip_contents(file_path)
            elif "python_file" in item_tags:
                self.execution_manager.run_python_file(file_path)
            elif "exe_file" in item_tags:
                self.execution_manager.run_executable_file(file_path)
            elif "folder_item" in item_tags:
                new_folder_path = self.file_list.item(selected_item, "values")[2]
                self.file_browser.populate_file_list(new_folder_path)
            elif "parent_folder_item" in item_tags:
                parent_folder_path = self.file_list.item(selected_item, "values")[2]
                self.file_browser.populate_file_list(parent_folder_path)
            elif "other_file" in item_tags:
                self.execution_manager.open_file_with_default_app(file_path)
            elif "mp3_file" in item_tags:
                self.execution_manager.play_mp3_file(file_path)
            elif "db_file" in item_tags:
                self.execution_manager.open_file_with_default_app(file_path)
            elif "json_file" in item_tags:
                self._show_json_viewer(file_path)
            elif "markdown_file" in item_tags:
                self._show_markdown_viewer(file_path)
        except IndexError:
            print(f"❗ Hata: Dosya yolu alınamadı: {selected_item}")
            messagebox.showerror("Hata", "Seçili dosyanın yolu alınamadı.")
        except Exception as e:
            print(f"❗ Çift tıklama işlenirken hata: {e}")
            messagebox.showerror("Hata", f"Dosya çalıştırılırken beklenmedik hata:\n{e}")

    def sort_file_list_by_column(self, column_id):
        """Dosya listesini belirtilen sütuna göre sıralar."""
        pm_aux_dialogs.sort_file_list_by_column(self, column_id)

    def _update_file_list_header_indicators(self):
        """Dosya listesi başlıklarındaki sıralama göstergelerini günceller."""
        pm_aux_dialogs.update_file_list_header_indicators(self)

    def run_python_file(self, file_path, source=None):
        self.execution_manager.run_python_file(file_path, source)

    def run_executable_file(self, file_path, source=None):
        self.execution_manager.run_executable_file(file_path, source)

    def show_file_context_menu(self, event):
        """Dosya listesinde sağ tıklandığında içerik menüsünü gösterir."""
        pm_context_menus.show_file_context_menu(self, event)

    def show_dir_context_menu(self, event):
        """Klasör ağacında sağ tıklandığında içerik menüsünü gösterir."""
        pm_context_menus.show_dir_context_menu(self, event)

    def create_right_click_menu_DEPRECATED(self, tree):
        """Dosya listesi için sağ tık menüsü oluşturur."""
        return pm_context_menus.create_right_click_menu_DEPRECATED(self, tree)

    def _show_markdown_viewer(self, file_path):
        """Markdown dosyasını formatlanmış olarak gösteren pencere açar."""
        from pm_markdown_viewer import MarkdownViewerWindow
        MarkdownViewerWindow(self, file_path)

    def _show_json_viewer(self, file_path):
        """JSON dosyasını formatlı olarak gösteren pencere açar."""
        pm_aux_dialogs.show_json_viewer(self, file_path)

    def _open_python_editor(self, file_path):
        """Python editörü penceresi açar."""
        try:
            editor = PythonEditor(self, file_path, False)
            self.db.add_history(f"Python Editörü: {file_path}", "python_editor")
        except Exception as e:
            print(f"Python editörü açılırken hata oluştu: {e}")
            messagebox.showerror("Hata", f"Python editörü açılırken hata oluştu:\n{e}", parent=self)

    @staticmethod
    def format_file_size(size_bytes):
        """Dosya boyutunu uygun birimle (KB, MB, GB) formatlı string olarak döndürür."""
        return pm_aux_dialogs.format_file_size(size_bytes)

    def show_folder_properties(self, folder_path):
        """Klasör özelliklerini hesaplar ve bir bilgi penceresinde görüntüler."""
        pm_aux_dialogs.show_folder_properties(self, folder_path)

    def _handle_compression_success(self, folder_name, abs_zip_file_path, abs_backup_dir_path):
        self.action_manager._handle_compression_success(folder_name, abs_zip_file_path, abs_backup_dir_path)

    def _handle_compression_cancelled(self, folder_name):
        self.action_manager._handle_compression_cancelled(folder_name)

    def _handle_compression_error(self, folder_name, e, abs_zip_file_path):
        self.action_manager._handle_compression_error(folder_name, e, abs_zip_file_path)

    def _handle_exe_conversion_success(self, original_py_name, exe_path):
        self.action_manager._handle_exe_conversion_success(original_py_name, exe_path)

    def _handle_exe_conversion_error(self, original_py_name, error_message):
        self.action_manager._handle_exe_conversion_error(original_py_name, error_message)

    def _finalize_exe_conversion_ui(self):
        self.action_manager._finalize_exe_conversion_ui()

    def _finalize_search_ui(self):
        self.search_manager._finalize_search_ui()

    def _handle_search_error(self, error):
        self.search_manager._handle_search_error(error)

    def _show_search_results(self, found_files_details, pattern, root_folder_searched):
        self.search_manager._show_search_results(found_files_details, pattern, root_folder_searched)

    def _finalize_word_search_ui(self):
        self.search_manager._finalize_word_search_ui()

    def _handle_word_search_error(self, error):
        self.search_manager._handle_word_search_error(error)

    def _show_word_search_results(self, found_items, search_word, root_folder_searched):
        self.search_manager._show_word_search_results(found_items, search_word, root_folder_searched)

    def edit_description(self, file_path, item_id):
        self.file_browser.edit_description(file_path, item_id)

    def open_general_settings_dialog(self):
        """Genel ayarlar penceresini açar (Exclusion List vb.)."""
        from pm_ui_dialogs import GeneralSettingsWindow
        GeneralSettingsWindow(self)

    def open_window_settings_dialog(self):
        """Pencere geometrisi ayarlarını yönetmek için pencere açar."""
        pm_aux_dialogs.open_window_settings_dialog(self)

    def show_help(self):
        """Yardım penceresini gösterir."""
        import os, webbrowser
        html_path = os.path.join(self.base_path, 'pm_help.html')
        if os.path.exists(html_path):
            webbrowser.open_new_tab(f'file:///{html_path.replace("\\","/")}')
        else:
            messagebox.showerror("Yardım Bulunamadı", f"'{html_path}' dosyası bulunamadı.", parent=self)

    # --- MP3 Kontrol Delegasyon Metodları ---
    def _format_time(self, seconds):
        return self.mp3_controller._format_time(seconds)

    def show_mp3_controls(self, duration_sec, filename):
        self.mp3_controller.show_mp3_controls(duration_sec, filename)

    def hide_mp3_controls(self):
        self.mp3_controller.hide_mp3_controls()

    def update_mp3_play_pause_button_state(self, paused):
        self.mp3_controller.update_mp3_play_pause_button_state(paused)

    def on_mp3_play_pause(self):
        self.mp3_controller.on_mp3_play_pause()

    def on_mp3_stop(self):
        self.mp3_controller.on_mp3_stop()

    def on_mp3_seek_start(self, event=None):
        self.mp3_controller.on_mp3_seek_start(event)

    def on_mp3_seek_end(self, event=None):
        self.mp3_controller.on_mp3_seek_end(event)

    def on_mp3_seek_user_initiated(self, value_str):
        self.mp3_controller.on_mp3_seek_user_initiated(value_str)

    def _start_mp3_polling(self):
        self.mp3_controller._start_mp3_polling()

    def _stop_mp3_polling(self):
        self.mp3_controller._stop_mp3_polling()

    def _poll_mp3_status(self):
        self.mp3_controller._poll_mp3_status()

    def show_about(self):
        """Hakkında penceresini gösterir."""
        messagebox.showinfo(
            "Hakkında - Python Program Yöneticisi",
            "Bu program Gemini yardımı ile Mayıs 2025 tarihinde\n"
            "Dr. Mustafa Afyonluoğlu tarafından yazılmıştır.",
            parent=self
        )

    def show_dependency_analysis(self, file_path):
        """Python dosyası için dependency analizi yapıp sonuçları gösterir."""
        from pm_dependency_dialog import DependencyAnalysisDialog
        DependencyAnalysisDialog(self, file_path)

    def analyze_python_methods_for_path(self, file_path):
        """Belirtilen Python dosyası için metod analizi yapar."""
        try:
            analyzer = MethodAnalyzer(self)
            analyzer.show_analysis_window(file_path)
            self.db.add_history(f"Metod Analizi: {file_path}", "method_analysis")
        except Exception as e:
            print(f"❗ Metod analizi sırasında hata: {e}")
            messagebox.showerror("Hata", f"Metod analizi sırasında hata oluştu:\n{str(e)}")


if __name__ == "__main__":
    print("####################################################################################")
    print("    🔸  Bu dosya doğrudan çalıştırılamaz, Python Program Yöneticisi GUI modülüdür.")
    print("####################################################################################")
