# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, messagebox
import os
import json  # Sütun genişliklerini kaydetmek/yüklemek için

from pm_python_editor import PythonEditor
from pm_exclusion_utils import ExclusionManager  # Merkezi exclusion yönetimi


@staticmethod
def format_file_size(size_bytes):
    """Dosya boyutunu uygun birimle (KB, MB, GB) formatlı string olarak döndürür."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 ** 2:
        return f"{size_bytes / 1024:,.2f} KB"
    elif size_bytes < 1024 ** 3:
        return f"{size_bytes / (1024 ** 2):,.2f} MB"
    else:
        return f"{size_bytes / (1024 ** 3):,.2f} GB"


# --- Arama Sonuçları Penceresi Sınıfı ---
class SearchResultsWindow(tk.Toplevel):
    """Dosya arama sonuçlarını tablo halinde gösteren pencere sınıfı."""

    def __init__(self, parent, found_files_details, pattern, root_folder_searched):
        super().__init__(parent)
        self.parent = parent
        self.found_files_details = found_files_details
        self.pattern = pattern
        self.root_folder_searched = root_folder_searched
        
        # Global exclusion list'i al
        self.global_exclusion = parent.db.get_global_exclusion_list() or ""
        self.exclusion_patterns = [p.strip() for p in self.global_exclusion.split(',') if p.strip()]
        
        # Hariç tutulan dosya sayısını hesapla
        self.excluded_count = 0
        for file_info in self.found_files_details:
            file_path = file_info['path']
            file_name = os.path.basename(file_path)
            if self._is_excluded(file_path, file_name):
                self.excluded_count += 1
        
        # Pencere başlığı (hariç tutulan sayısı dahil)
        total_count = len(found_files_details)
        if self.excluded_count > 0:
            title_text = f"Arama Sonuçları - '{pattern}' (Toplam {total_count} eşleşme, {self.excluded_count} tanesi hariç tutulan dosyalarda)"
        else:
            title_text = f"Arama Sonuçları - '{pattern}' ({total_count} eşleşme)"
        self.title(title_text)
        self.transient(parent)
        self.grab_set()

        self.parent.load_or_center_window("search_results", self, 800, 500)

        self.protocol("WM_DELETE_WINDOW", self._on_closing)
        self.bind("<Escape>", lambda e: self._on_closing())

        # Ana frame
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Üst bilgi frame'i
        top_frame = ttk.Frame(main_frame)
        top_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Bilgi etiketi
        if self.excluded_count > 0:
            info_text = f"'{pattern}' deseni için '{os.path.basename(root_folder_searched)}' klasöründe {total_count} dosya bulundu ({self.excluded_count} tanesi hariç tutulan)."
        else:
            info_text = f"'{pattern}' deseni için '{os.path.basename(root_folder_searched)}' klasöründe {total_count} dosya bulundu."
        ttk.Label(top_frame, text=info_text).pack(side=tk.LEFT)
        
        # Hariç tutulanları gizle checkbox'ı
        self.hide_excluded_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(top_frame, text="Hariç Tutulanları Gizle", 
                       variable=self.hide_excluded_var,
                       command=self._toggle_excluded_visibility).pack(side=tk.RIGHT)

        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        # Treeview oluştur
        columns = ("Dosya Adı", "Yol", "Boyut", "Değiştirilme Tarihi")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=20)

        # Sütun başlıklarını ayarla
        for col in columns:
            self.tree.heading(col, text=col)
            if col == "Dosya Adı":
                self.tree.column(col, width=200)
            elif col == "Yol":
                self.tree.column(col, width=350)
            elif col == "Boyut":
                self.tree.column(col, width=100, anchor="e")
            elif col == "Değiştirilme Tarihi":
                self.tree.column(col, width=150, anchor="center")
        
        # Exclusion list'e uyan dosyalar için açık kırmızı arka plan rengi
        self.tree.tag_configure("excluded_file", background="#FFCCCC")
        
        # Scrollbar ekle
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack tree ve scrollbar
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Verileri ekle
        self._populate_tree()
        
        # Buton frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Butonlar
        ttk.Button(button_frame, text="Dosyayı Aç", command=self.open_selected_file).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="Klasörü Aç", command=self.open_containing_folder).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="Kapat", command=self.destroy).pack(side=tk.RIGHT)
        
        self.tree.bind("<Button-3>", self.show_context_menu)
        self.tree.bind("<Double-1>", lambda e: self.open_selected_file())

    def _populate_tree(self):
        """Treeview'a dosyaları ekler."""
        # Mevcut öğeleri temizle
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        hide_excluded = self.hide_excluded_var.get()
        
        for file_info in self.found_files_details:
            file_path = file_info['path']
            file_name = os.path.basename(file_path)
            file_size = format_file_size(file_info['size_kb']*1024)
            modified_date = file_info['modified']
            
            # Exclusion kontrolü
            is_excluded = self._is_excluded(file_path, file_name)
            
            # Hariç tutulanları gizle seçili ise ve dosya hariç tutulmuşsa atla
            if hide_excluded and is_excluded:
                continue
            
            tags = ("excluded_file",) if is_excluded else ()
            self.tree.insert("", tk.END, values=(file_name, file_path, file_size, modified_date), tags=tags)

    def _toggle_excluded_visibility(self):
        """Hariç tutulanları gizle/göster."""
        self._populate_tree()

    def _is_excluded(self, file_path, file_name):
        """Dosyanın exclusion list'e uyup uymadığını kontrol eder."""
        if not self.exclusion_patterns:
            return False
        
        # Merkezi ExclusionManager kullan
        exclusion_manager = ExclusionManager(self.global_exclusion)
        return exclusion_manager.is_file_excluded(file_name, file_path, self.root_folder_searched)

    def show_context_menu(self, event):
        """Sağ tık menüsünü göster"""
        context_menu = tk.Menu(self, tearoff=0)
        context_menu.add_command(label="Dosyayı Pyton Editörde Aç", command=self.open_file_in_editor)
        # context_menu.add_command(label="Bu dosyayı Aç", command=self.open_selected_file)
        context_menu.add_command(label="Klasörü Aç", command=self.open_containing_folder)
        context_menu.tk_popup(event.x_root, event.y_root)
     
    def open_file_location(self):
        """Seçilen dosyanın bulunduğu klasörü aç"""
        try:
            selection = self.tree.selection()
            if not selection:
                return

            selected_item = self.tree.item(selection[0])["values"][1]  # Yol sütunu
            print(f"⚡ Seçilen Dosya: {selected_item}")
            self.parent.file_browser.go_to_file(selected_item)

        except Exception as e:
            print(f"❗  HATA: Klasör açılırken hata oluştu: {e}")

    def open_file_in_editor(self):
        """Arama sonuç listesinde çift tıklanan veya seçilen dosyayı dahili Python editöründe açar."""
        print("⚡ Seçilen dosya Pyton editörde açılıyor...")
        selection = self.tree.selection()
        selected_item = self.tree.item(selection[0])["values"][1]  # Yol sütunu

        self.grab_release()

        # Python editörde dosyayı aç
        editor = PythonEditor(self.parent, selected_item, read_only=False)

        # Editör penceresini en üste getir
        editor.window.deiconify()
        editor.window.attributes('-topmost', True)
        editor.window.focus_force()
        editor.window.after(100, lambda: editor.window.attributes('-topmost', False))

    def open_selected_file(self):
        """Seçili dosyayı varsayılan uygulamayla aç"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Seçim Yok", "Lütfen açılacak bir dosya seçin.", parent=self)
            return
        
        file_path = self.tree.item(selected[0])["values"][1]  # Yol sütunu
        try:
            os.startfile(file_path)
        except Exception as e:
            messagebox.showerror("Hata", f"Dosya açılamadı:\n{e}", parent=self)
    
    def open_containing_folder(self):
        """Seçili dosyanın bulunduğu klasörü aç"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Seçim Yok", "Lütfen bir dosya seçin.", parent=self)
            return
        
        file_path = self.tree.item(selected[0])["values"][1]  # Yol sütunu
        folder_path = os.path.dirname(file_path)
        try:
            os.startfile(folder_path)
        except Exception as e:
            messagebox.showerror("Hata", f"Klasör açılamadı:\n{e}", parent=self.window)

    def _on_closing(self):
        """Pencere kapatılırken geometriyi kaydet"""
        geom = self.winfo_geometry()
        self.parent.db.save_window_geometry("search_results", geom)
        self.destroy()


# --- Kelime Arama Sonuçları Penceresi Sınıfı ---
class WordSearchResultsWindow(tk.Toplevel):
    """Dosya içi kelime arama sonuçlarını gösteren pencere sınıfı."""

    def __init__(self, app_instance, found_items, search_word, root_folder_searched):
        super().__init__(app_instance)
        self.app = app_instance
        self.root_folder_searched = root_folder_searched
        self.found_items = found_items  # Verileri sakla
        self.search_word = search_word
        
        # Global exclusion list'i al
        self.global_exclusion = app_instance.db.get_global_exclusion_list() or ""
        self.exclusion_patterns = [p.strip() for p in self.global_exclusion.split(',') if p.strip()]
        
        # Hariç tutulan eşleşme sayısını hesapla
        self.excluded_count = 0
        for file_path, line_num, line_content in found_items:
            file_name = os.path.basename(file_path)
            if self._is_excluded(file_path, file_name):
                self.excluded_count += 1
        
        # Pencere başlığı (hariç tutulan sayısı dahil)
        total_count = len(found_items)
        if self.excluded_count > 0:
            title_text = f"Kelime Arama Sonuçları: '{search_word}' (Toplam {total_count} eşleşme, {self.excluded_count} tanesi hariç tutulan dosyalarda)"
        else:
            title_text = f"Kelime Arama Sonuçları: '{search_word}' ({total_count} eşleşme)"
        self.title(title_text)

        self.app.load_or_center_window("word_search_results", self, 900, 600)

        self.protocol("WM_DELETE_WINDOW", self._on_closing)
        self.bind("<Escape>", lambda e: self._on_closing())

        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(expand=True, fill=tk.BOTH)
        main_frame.rowconfigure(1, weight=1)  # Treeview satırı genişlesin
        main_frame.columnconfigure(0, weight=1)
        
        # Üst bilgi frame'i
        top_frame = ttk.Frame(main_frame)
        top_frame.grid(row=0, column=0, columnspan=2, sticky='ew', pady=(0, 5))
        
        # Bilgi etiketi
        if self.excluded_count > 0:
            info_text = f"'{search_word}' için {total_count} eşleşme bulundu ({self.excluded_count} tanesi hariç tutulan dosyalarda)."
        else:
            info_text = f"'{search_word}' için {total_count} eşleşme bulundu."
        ttk.Label(top_frame, text=info_text).pack(side=tk.LEFT)
        
        # Hariç tutulanları gizle checkbox'ı
        self.hide_excluded_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(top_frame, text="Hariç Tutulanları Gizle", 
                       variable=self.hide_excluded_var,
                       command=self._toggle_excluded_visibility).pack(side=tk.RIGHT)

        # Sütunlar: Dosya Yolu, Satır No, Satır İçeriği
        self.results_tree = ttk.Treeview(main_frame, columns=("line_no", "line_content"))
        self.results_tree.heading("#0", text="Dosya Yolu", anchor='w')
        self.results_tree.heading("line_no", text="Satır No", anchor='w')
        self.results_tree.heading("line_content", text="Satır İçeriği", anchor='w')

        self.results_tree.column("#0", width=300, stretch=tk.YES, anchor='w')
        self.results_tree.column("line_no", width=80, stretch=tk.NO, anchor='center')
        self.results_tree.column("line_content", width=500, stretch=tk.YES, anchor='w')

        # Exclusion list'e uyan dosyalar için açık kırmızı arka plan rengi
        self.results_tree.tag_configure("excluded_file", background="#FFCCCC")

        self.results_tree.bind('<Double-Button-1>', self._on_double_click)

        # Kaydedilmiş sütun genişliklerini yükle
        saved_widths_json = self.app.db.get_setting("word_search_results_column_widths")
        if saved_widths_json:
            try:
                saved_widths = json.loads(saved_widths_json)
                if isinstance(saved_widths, dict):
                    for col_id, width_val in saved_widths.items():
                        if col_id in ("#0", "line_no", "line_content"):
                            try:
                                self.results_tree.column(col_id, width=int(width_val))
                            except (ValueError, tk.TclError) as e_col:
                                print(f"HATA: Kelime arama '{col_id}' sütun genişliği ({width_val}) uygulanamadı: {e_col}")
            except json.JSONDecodeError as e:
                print(f"HATA: Kayıtlı kelime arama sütun genişlikleri okunamadı (JSON): {e}")

        self.results_tree.grid(row=1, column=0, sticky='nsew')
        scrollbar_y = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=scrollbar_y.set)
        scrollbar_y.grid(row=1, column=1, sticky='ns')

        scrollbar_x = ttk.Scrollbar(main_frame, orient=tk.HORIZONTAL, command=self.results_tree.xview)
        self.results_tree.configure(xscrollcommand=scrollbar_x.set)
        scrollbar_x.grid(row=2, column=0, sticky='ew')

        # Verileri ekle
        self._populate_tree()

        close_button = ttk.Button(main_frame, text="Kapat", command=self._on_closing)
        close_button.grid(row=3, column=0, columnspan=2, pady=(10,0))

        self.grab_set()
        self.focus_set()
        self.wait_window(self)

    def _populate_tree(self):
        """Treeview'a sonuçları ekler."""
        # Mevcut öğeleri temizle
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        hide_excluded = self.hide_excluded_var.get()
        
        for file_path, line_num, line_content in self.found_items:
            icon_to_use = self.app.file_icon if self.app.file_icon else None
            
            # Exclusion kontrolü
            file_name = os.path.basename(file_path)
            is_excluded = self._is_excluded(file_path, file_name)
            
            # Hariç tutulanları gizle seçili ise ve dosya hariç tutulmuşsa atla
            if hide_excluded and is_excluded:
                continue
            
            tags = ("excluded_file",) if is_excluded else ()
            self.results_tree.insert("", tk.END, text=file_path, image=icon_to_use,
                                     values=(line_num, line_content), tags=tags)

    def _toggle_excluded_visibility(self):
        """Hariç tutulanları gizle/göster."""
        self._populate_tree()

    def _is_excluded(self, file_path, file_name):
        """Dosyanın exclusion list'e uyup uymadığını kontrol eder."""
        if not self.exclusion_patterns:
            return False
        
        # Merkezi ExclusionManager kullan
        exclusion_manager = ExclusionManager(self.global_exclusion)
        return exclusion_manager.is_file_excluded(file_name, file_path, self.root_folder_searched)

    def _on_double_click(self, event):
        """Liste öğesine çift tıklandığında dosyayı editörde aç."""

        # print("⚡ Kelime arama sonuçlarına çift tıklandı.")
        selected_item_id = event.widget.focus()
        if selected_item_id:
            item_data = event.widget.item(selected_item_id)
            selected_item = item_data['values']
            dosya = item_data['text']
            satir = selected_item[0]
            print(f"   📂 Dosya: {dosya}")
            print(f"   ⚡ Satır: {satir}")
            line_number = int(satir)

            self.grab_release()

            # Python editörde dosyayı aç
            editor = PythonEditor(self.app, dosya, read_only=False)

            try:
                editor.open_file_at_line(dosya, line_number)                
            except ValueError:
                print(f"    HATA: Satır numarası parse edilemedi: {satir}")

            # Editör penceresini en üste getir
            editor.window.deiconify()  # Pencereyi göster
            editor.window.attributes('-topmost', True)  # En üste getir
            editor.window.focus_force()  # Focus ver
            editor.window.after(100, lambda: editor.window.attributes('-topmost', False))  # Kısa süre sonra topmost'u kaldır

    def _on_closing(self):
        """Kelime arama penceresi kapatılırken pencere boyutunu veritabanına kaydeder ve kaynakları temizler."""
        geom = self.winfo_geometry()
        self.app.db.save_window_geometry("word_search_results", geom)
        # Sütun genişliklerini kaydet
        try:
            col_widths = {
                "#0": self.results_tree.column("#0", "width"),
                "line_no": self.results_tree.column("line_no", "width"),
                "line_content": self.results_tree.column("line_content", "width")
            }
            self.app.db.set_setting("word_search_results_column_widths", json.dumps(col_widths))
        except Exception as e:
            print(f"HATA: Kelime arama listesi sütun genişlikleri kaydedilemedi: {e}")
        self.destroy()


# --- Genel Ayarlar Penceresi Sınıfı ---
class GeneralSettingsWindow(tk.Toplevel):
    """Program geneli ayarlar için pencere sınıfı."""
    def __init__(self, app_instance):
        super().__init__(app_instance)
        self.app = app_instance
        self.title("Genel Ayarlar")
        self.transient(app_instance)
        self.grab_set()
        self.resizable(True, True)

        self.app.load_or_center_window("general_settings", self, 500, 450)

        self.protocol("WM_DELETE_WINDOW", self._on_closing)
        self.bind("<Escape>", lambda e: self._on_closing())

        # Ana frame
        main_frame = ttk.Frame(self, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Başlık
        title_label = ttk.Label(main_frame, text="Program Geneli Hariç Tutma Listesi", 
                                font=("TkDefaultFont", 11, "bold"))
        title_label.pack(anchor=tk.W, pady=(0, 10))

        # Açıklama
        desc_label = ttk.Label(main_frame, 
                               text="Aşağıdaki dosya ve klasörler, ZIP sıkıştırma ve klasör özellikleri\n"
                                    "hesaplamaları sırasında dikkate alınmayacaktır.\n"
                                    "Virgülle ayırarak birden fazla desen girebilirsiniz.",
                                font=("TkDefaultFont", 9), 
                                foreground="#061875")
        desc_label.pack(anchor=tk.W, pady=(0, 10))

        # Exclusion list giriş alanı
        ttk.Label(main_frame, text="Hariç Tutma Listesi:").pack(anchor=tk.W,pady=(5, 2))
        
        # Daha önce kaydedilmiş değeri al
        saved_exclusion = self.app.db.get_global_exclusion_list() or ""
        self.exclusion_var = tk.StringVar(value=saved_exclusion)
        
        # Text widget kullanarak çok satırlı giriş
        self.exclusion_text = tk.Text(main_frame, height=6, width=55, wrap=tk.WORD)
        self.exclusion_text.pack(fill=tk.X, pady=(0, 5))
        self.exclusion_text.insert("1.0", saved_exclusion)
        
        # Örnek desenleri göster
        examples_label = ttk.Label(main_frame, 
                                   text="Örnekler: __pycache__\\*.*, *.pyc, .git\\*.*, *.log",
                                   font=("TkDefaultFont", 10), foreground="#045A5F")
        examples_label.pack(anchor=tk.W, pady=(0, 15))

        # Butonlar
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(button_frame, text="Kaydet", command=self._on_save).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="İptal", command=self._on_closing).pack(side=tk.LEFT)
        ttk.Button(button_frame, text="Varsayılanlara Sıfırla", command=self._on_reset).pack(side=tk.RIGHT)

        self.exclusion_text.focus_set()

    def _on_save(self):
        """Ayarları kaydet ve pencereyi kapat."""
        exclusion_list = self.exclusion_text.get("1.0", tk.END).strip()
        # Virgüllerle ayrılmış değerleri normalize et
        if exclusion_list:
            patterns = [p.strip() for p in exclusion_list.replace('\n', ',').split(',') if p.strip()]
            exclusion_list = ", ".join(patterns)
        
        self.app.db.set_global_exclusion_list(exclusion_list)
        print(f"🔧 DEBUG: Global exclusion list kaydedildi: '{exclusion_list}'")
        messagebox.showinfo("Bilgi", "Genel ayarlar başarıyla kaydedildi.", parent=self)
        self._on_closing()

    def _on_reset(self):
        """Varsayılan değerlere sıfırla."""
        if messagebox.askyesno("Onay", "Hariç tutma listesini sıfırlamak istediğinizden emin misiniz?", parent=self):
            self.exclusion_text.delete("1.0", tk.END)
            self.exclusion_text.insert("1.0", "__pycache__\\*.*, *.pyc\\*.*, .git\\*.*, , *env\\*.*")

    def _on_closing(self):
        """Pencere kapatılırken geometriyi kaydet."""
        geom = self.winfo_geometry()
        self.app.db.save_window_geometry("general_settings", geom)
        self.destroy()


if __name__ == "__main__":
    print("######################################################################")
    print("    🔸  Bu dosya doğrudan çalıştırılamaz, UIDialog modülüdür.")
    print("######################################################################")
