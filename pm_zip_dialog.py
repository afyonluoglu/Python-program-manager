# -*- coding: utf-8 -*-

import os
import json
import tempfile
import zipfile
import subprocess
import platform
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from pm_python_editor import PythonEditor
from pm_ui_dialogs import format_file_size


# --- ZIP Dosyası İçeriği Penceresi Sınıfı ---
class ZipContentsWindow(tk.Toplevel):
    """ZIP arşivi içeriğini görüntüleyen ve dosya çıkarma/çalıştırma işlemleri sunan pencere sınıfı."""

    def __init__(self, app_instance, zip_items_info, zip_filename, zip_file_path=None):
        super().__init__(app_instance)
        self.app = app_instance
        self.zip_file_path = zip_file_path
        print(f"ZIP dosyası yolu: {self.zip_file_path}")
        self.title(f"ZIP İçeriği: {zip_filename} ({len(zip_items_info)} öğe)")

        self.app.load_or_center_window("zip_contents", self, 700, 500)

        self.protocol("WM_DELETE_WINDOW", self._on_closing)
        self.bind("<Escape>", lambda e: self._on_closing())

        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(expand=True, fill=tk.BOTH)
        main_frame.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)

        # Sütunlar: Ad, Tür, Boyut (byte), Değiştirme Tarihi
        self.contents_tree = ttk.Treeview(main_frame, columns=("type", "size", "modified"))
        self.contents_tree.heading("#0", text="Ad", anchor='w')
        self.contents_tree.heading("type", text="Tür", anchor='w')
        self.contents_tree.heading("size", text="Boyut (byte)", anchor='e') # Sayılar için sağa hizalı
        self.contents_tree.heading("modified", text="Değiştirilme Tarihi", anchor='w')

        self.contents_tree.column("#0", width=300, stretch=tk.YES, anchor='w')
        self.contents_tree.column("type", width=80, stretch=tk.NO, anchor='w')
        self.contents_tree.column("size", width=100, stretch=tk.NO, anchor='e')
        self.contents_tree.column("modified", width=150, stretch=tk.NO, anchor='w')

        # Kaydedilmiş sütun genişliklerini yükle
        saved_widths_json = self.app.db.get_setting("zip_contents_column_widths")
        if saved_widths_json:
            try:
                saved_widths = json.loads(saved_widths_json)
                if isinstance(saved_widths, dict):
                    for col_id, width_val in saved_widths.items():
                        if col_id in ("#0", "type", "size", "modified"):
                            try:
                                self.contents_tree.column(col_id, width=int(width_val))
                            except (ValueError, tk.TclError) as e_col:
                                print(f"HATA: ZIP içerik '{col_id}' sütun genişliği ({width_val}) uygulanamadı: {e_col}")
            except json.JSONDecodeError as e:
                print(f"HATA: Kayıtlı ZIP içerik sütun genişlikleri okunamadı (JSON): {e}")

        self.contents_tree.grid(row=0, column=0, sticky='nsew')
        scrollbar_y = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.contents_tree.yview)
        self.contents_tree.configure(yscrollcommand=scrollbar_y.set)
        scrollbar_y.grid(row=0, column=1, sticky='ns')

        scrollbar_x = ttk.Scrollbar(main_frame, orient=tk.HORIZONTAL, command=self.contents_tree.xview)
        self.contents_tree.configure(xscrollcommand=scrollbar_x.set)
        scrollbar_x.grid(row=1, column=0, sticky='ew')

        for item_info in zip_items_info:
            item_name = item_info.filename
            item_type = "Klasör" if item_info.is_dir() else "Dosya"
            # item_size = f"{item_info.file_size:,}"
            item_size = f"{format_file_size(item_info.file_size)}"
            dt_tuple = item_info.date_time
            item_modified_str = f"{dt_tuple[0]:04d}-{dt_tuple[1]:02d}-{dt_tuple[2]:02d} {dt_tuple[3]:02d}:{dt_tuple[4]:02d}:{dt_tuple[5]:02d}"
            
            icon_to_use = None
            if item_info.is_dir():
                if self.app.folder_icon:
                    icon_to_use = self.app.folder_icon
            else: # Dosya ise
                filename_lower = item_name.lower()
                if filename_lower.endswith(".py") and self.app.file_icon: # .py için file_icon (python_file.png)
                    icon_to_use = self.app.file_icon
                elif filename_lower.endswith(".zip") and self.app.zip_icon:
                    icon_to_use = self.app.zip_icon
                elif filename_lower.endswith(".exe") and self.app.exe_icon:
                    icon_to_use = self.app.exe_icon
                elif filename_lower.endswith(".db") and self.app.db_icon: # DB ikonu
                    icon_to_use = self.app.db_icon
                elif self.app.unknown_icon: # Diğer tüm dosya türleri için unknown_icon
                    icon_to_use = self.app.unknown_icon

            # ZIP içindeki dosya yolunu tags olarak kaydet
            self.contents_tree.insert("", tk.END, text=item_name, image=icon_to_use, 
                                    values=(item_type, item_size, item_modified_str),
                                    tags=(item_info.filename,))
            
        close_button = ttk.Button(main_frame, text="Kapat", command=self._on_closing)
        close_button.grid(row=2, column=0, columnspan=2, pady=(10,0))

        self.bind_events()
        
        self.grab_set()
        self.focus_set()
        self.wait_window(self)

    def bind_events(self):
        """ZIP içerik görüntüleme penceresindeki fare tıklaması ve tuş etkileşimlerini bağlar."""
        # Çift tıklama ile dosya çalıştırma
        self.contents_tree.bind("<Double-1>", self.on_double_click)
        
        # Sağ tık menüsü
        self.contents_tree.bind("<Button-3>", self.show_context_menu)

    def _on_closing(self):
        """ZIP içerik penceresi kapatılırken geometriyi saklar ve pencereyi yok eder."""
        geom = self.winfo_geometry()
        self.app.db.save_window_geometry("zip_contents", geom)
        try:
            col_widths = { "#0": self.contents_tree.column("#0", "width"), "type": self.contents_tree.column("type", "width"), "size": self.contents_tree.column("size", "width"), "modified": self.contents_tree.column("modified", "width")}
            self.app.db.set_setting("zip_contents_column_widths", json.dumps(col_widths))
        except Exception as e:
            print(f"HATA: ZIP içerik listesi sütun genişlikleri kaydedilemedi: {e}")
        self.destroy()

    def on_double_click(self, event):
        """ZIP içindeki dosyayı geçici olarak çıkartıp çalıştırır."""
        selected_item = self.contents_tree.focus()
        if not selected_item or not self.zip_file_path:
            return
            
        try:
            # Seçili dosyanın ZIP içindeki yolunu al
            tags = self.contents_tree.item(selected_item, "tags")
            if not tags:
                return
            zip_internal_path = tags[0]
            
            temp_dir = tempfile.mkdtemp()  # Geçici klasör oluştur
            # Dosyayı ZIP'den çıkart
            with zipfile.ZipFile(self.zip_file_path, 'r') as zf:
                zf.extract(zip_internal_path, temp_dir)
            
            extracted_file_path = os.path.join(temp_dir, zip_internal_path)
            
            # Python dosyası ise çalıştır
            if zip_internal_path.lower().endswith('.py'):
                self.run_python_file(extracted_file_path)
            else:
                # Diğer dosya türleri için sistem varsayılan uygulamasıyla aç
                self.open_with_default_app(extracted_file_path)
                
        except Exception as e:
            messagebox.showerror("Hata", f"Dosya çalıştırılırken hata oluştu:\n{e}", parent=self.window)

    def run_python_file(self, file_path):
        """Python dosyasını çalıştırır."""
        try:
            # Python dosyasını yeni bir terminal penceresinde çalıştır
            system = platform.system()
            if system == "Windows":
                # Windows'ta dosya yolundaki ters slashları düzelt ve tırnak kullanımını düzelt
                normalized_path = os.path.normpath(file_path)
                subprocess.Popen(['cmd', '/c', 'start', 'cmd', '/k', 'python', normalized_path])
            elif system == "Darwin":  # macOS
                subprocess.Popen(['osascript', '-e', f'tell app "Terminal" to do script "python \\"{file_path}\\""'])
            elif system == "Linux":
                subprocess.Popen(['gnome-terminal', '--', 'python3', file_path])
            else:
                messagebox.showinfo("Bilgi", f"'{system}' sistemi için çalıştırma özelliği henüz desteklenmiyor.", parent=self.window)
        except Exception as e:
            messagebox.showerror("Çalıştırma Hatası", f"Python dosyası çalıştırılamadı:\n{e}", parent=self.window)

    def open_with_default_app(self, file_path):
        """Dosyayı sistem varsayılan uygulamasıyla açar."""
        try:
            system = platform.system()
            if system == "Windows":
                os.startfile(file_path)
            elif system == "Darwin":  # macOS
                subprocess.run(['open', file_path])
            elif system == "Linux":
                subprocess.run(['xdg-open', file_path])
        except Exception as e:
            messagebox.showerror("Açma Hatası", f"Dosya açılamadı:\n{e}", parent=self.window)

    def show_context_menu(self, event):
        """Sağ tık menüsünü gösterir."""
        selected_item = self.contents_tree.focus()
        if not selected_item:
            return
            
        # Seçili dosyanın ZIP içindeki yolunu al
        tags = self.contents_tree.item(selected_item, "tags")
        if not tags:
            return
        
        zip_internal_path = tags[0]
        is_python_file = zip_internal_path.lower().endswith('.py')
            
        context_menu = tk.Menu(self, tearoff=0)
        context_menu.add_command(label="Çalıştır", command=lambda: self.on_double_click(None))
        context_menu.add_separator()
        context_menu.add_command(label="Çıkart...", command=self.extract_file)
        
        # Sadece Python dosyaları için "İzle" seçeneğini ekle
        if is_python_file:
            context_menu.add_command(label="Python Dosyasını Aç", command=self.showPythonFileInEditor)
        
        try:
            context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            context_menu.grab_release()

    def showPythonFileInEditor(self):
        """Seçili Python dosyasını Python Editor'de readonly olarak gösterir."""
        selected_item = self.contents_tree.focus()
        if not selected_item:
            return

        # Seçili dosyanın ZIP içindeki yolunu al
        tags = self.contents_tree.item(selected_item, "tags")
        if not tags:
            return

        zip_internal_path = tags[0]
        print(f"⚡ ZIP içindeki dosya: {zip_internal_path}")

        # Sadece Python dosyalarını işle
        if not zip_internal_path.lower().endswith('.py'):
            messagebox.showinfo("Bilgi", "Bu özellik sadece Python dosyaları için kullanılabilir.", parent=self)
            return

        try:
            # Geçici klasör oluştur
            temp_dir = tempfile.mkdtemp()  # Geçici klasör oluştur
                
            # Dosyayı ZIP'den çıkart
            with zipfile.ZipFile(self.zip_file_path, 'r') as zf:
                zf.extract(zip_internal_path, temp_dir)
                
            extracted_file_path = os.path.join(temp_dir, zip_internal_path)
            print(f"⚡ İzlemek üzere çıkartılan Python dosyası: {extracted_file_path}")
                

            # Modal grab'ı geçici olarak kaldır
            self.grab_release()
            
            # Editörü readonly modunda oluştur
            editor = PythonEditor(self.app, extracted_file_path, read_only=True)
            
            # Editör penceresini en üste getir
            editor.window.deiconify()  # Pencereyi göster
            editor.window.attributes('-topmost', True)  # En üste getir
            editor.window.focus_force()  # Focus ver
            editor.window.after(100, lambda: editor.window.attributes('-topmost', False))  # Kısa süre sonra topmost'u kaldır
            
            # Modal grab'ı geri al
            # self.after(200, self.grab_set)

            # History'e kaydet
            self.app.db.add_history(f"Python Editörü (Readonly) - ZIP: {extracted_file_path}", "python_editor")
        except Exception as e:
            # Hata durumunda grab'ı geri al
            self.grab_set()
            messagebox.showerror("Hata", f"Python editörü açılırken hata oluştu:\n{e}", parent=self)

    def extract_file(self):
        """Seçili dosyayı ZIP'den kullanıcının seçtiği konuma çıkartır."""
        selected_item = self.contents_tree.focus()
        print(f"⚡ ZIP içeriği çıkartma işlemi başlatıldı. Seçili öğe: {selected_item}")
        print(f"⚡ ZIP dosyası yolu: {self.zip_file_path}")
        if not selected_item or not self.zip_file_path:
            return
            
        try:
            # Seçili dosyanın ZIP içindeki yolunu al
            tags = self.contents_tree.item(selected_item, "tags")
            print(f"⚡ ZIP içindeki etiketler: {tags}")
            if not tags:
                return
            zip_internal_path = tags[0]
            
            # Dosya adını al
            filename = os.path.basename(zip_internal_path)
            print(f"♦️ Çıkartılacak dosya: {filename} (ZIP içindeki yol: {zip_internal_path})")
            
            try:
                # Kullanıcıdan çıkartma konumunu sor
                save_path = filedialog.asksaveasfilename(
                    title=f"'{filename}' dosyasını nereye çıkartmak istiyorsunuz?",
                    initialfile=filename,
                    parent=self.app
                )
            except Exception as e:
                print(f"HATA: Çıkartma konumu seçilirken hata oluştu: {e}")
                messagebox.showerror("Hata", f"Çıkartma konumu seçilirken hata oluştu:\n{e}", parent=self.window)
                return              
            print(f"♦️ Çıkartma konumu: {save_path}")
            if not save_path:
                return
                
            # Dosyayı ZIP'den çıkart
            with zipfile.ZipFile(self.zip_file_path, 'r') as zf:
                # Dosyayı oku ve hedef konuma yaz
                with zf.open(zip_internal_path) as source, open(save_path, 'wb') as target:
                    target.write(source.read())
            
            messagebox.showinfo("Başarılı", f"'{filename}' dosyası başarıyla çıkartıldı:\n{save_path}", parent=self.app)
            history_message = f"'{filename}' dosyası ZIP içeriğinden çıkartıldı: {save_path}"
            self.app.db.add_history(f"ZIP Dosya çıkartıldı: {history_message}", event_type="zip_extraction")

        except Exception as e:
            print(f"HATA: ZIP içeriği çıkartılırken hata oluştu: {e}")
            messagebox.showerror("Çıkartma Hatası", f"Dosya çıkartılırken hata oluştu:\n{e}", parent=self.app)
