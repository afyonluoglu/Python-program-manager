# -*- coding: utf-8 -*-

import os
import json
import tkinter as tk
from tkinter import ttk, messagebox
from pm_exclusion_utils import ExclusionManager


def show_json_viewer(app, file_path):
    """JSON dosyasını formatlı olarak gösteren pencere açar."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            json_content = f.read()
        
        # JSON'u parse edip güzelce formatla
        try:
            parsed_json = json.loads(json_content)
            formatted_content = json.dumps(parsed_json, indent=2, ensure_ascii=False, sort_keys=True)
        except json.JSONDecodeError:
            # Eğer geçerli JSON değilse ham içeriği göster
            formatted_content = json_content
        
        # JSON görüntüleyici penceresi
        json_window = tk.Toplevel(app)
        json_window.title(f"JSON Görüntüleyici - {os.path.basename(file_path)}")
        json_window.resizable(True, True)
        
        # Geometri yönetimi
        app.load_or_center_window("json_viewer", json_window, 700, 500)
        
        def on_json_closing():
            geom = json_window.winfo_geometry()
            app.db.save_window_geometry("json_viewer", geom)
            json_window.destroy()
        
        json_window.protocol("WM_DELETE_WINDOW", on_json_closing)
        json_window.bind("<Escape>", lambda e: on_json_closing())
        
        # Ana frame
        main_frame = ttk.Frame(json_window)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Başlık
        title_label = ttk.Label(main_frame, text=f"📄 {os.path.basename(file_path)}", 
                               font=("Arial", 12, "bold"))
        title_label.pack(pady=(0, 10))
        
        # Text widget ve scrollbar
        text_frame = ttk.Frame(main_frame)
        text_frame.pack(fill="both", expand=True)
        
        text_widget = tk.Text(text_frame, font=("Consolas", 10), wrap=tk.NONE)
        v_scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=text_widget.yview)
        h_scrollbar = ttk.Scrollbar(text_frame, orient="horizontal", command=text_widget.xview)
        
        text_widget.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Grid layout
        text_widget.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")
        
        text_frame.grid_rowconfigure(0, weight=1)
        text_frame.grid_columnconfigure(0, weight=1)
        
        # JSON içeriğini ekle
        text_widget.insert("1.0", formatted_content)
        text_widget.configure(state="disabled")
        
        # Butonlar frame
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill="x", pady=(10, 10))
        
        # Kopyala butonu
        def copy_json():
            json_window.clipboard_clear()
            json_window.clipboard_append(formatted_content)
            messagebox.showinfo("Başarılı", "JSON içeriği panoya kopyalandı!", parent=json_window)
        
        copy_button = ttk.Button(buttons_frame, text="📋 Kopyala", command=copy_json)
        copy_button.pack(side="left", padx=(10, 10))
        
        # Varsayılan uygulama ile aç butonu
        default_button = ttk.Button(buttons_frame, text="🔗 Varsayılan Uygulama", 
                                   command=lambda: app.execution_manager.open_file_with_default_app(file_path))
        default_button.pack(side="left")
        
        # Kapat butonu
        close_button = ttk.Button(buttons_frame, text="❌ Kapat", command=on_json_closing)
        close_button.pack(side="right", padx=(10, 10))
        
        # Modal pencere
        json_window.transient(app)
        json_window.grab_set()
        json_window.focus_set()
        
        # History'ye kaydet
        app.db.add_history(f"JSON Görüntülendi: {file_path}", "json_viewer")
        
    except Exception as e:
        messagebox.showerror("JSON Görüntüleme Hatası", 
                           f"JSON dosyası görüntülenirken hata oluştu:\n{e}", 
                           parent=app)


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


def show_folder_properties(app, folder_path):
    """Klasör özelliklerini hesaplar ve bir bilgi penceresinde görüntüler."""
    global_exclusion = app.db.get_global_exclusion_list() or ""
    exclusion_manager = ExclusionManager(global_exclusion)
    
    debug_info = exclusion_manager.get_debug_info()
    print(f"🔧 DEBUG: Klasör pattern'leri: {debug_info['dir_patterns']}")
    print(f"🔧 DEBUG: Dosya pattern'leri: {debug_info['file_patterns']}")
    
    def calculate_folder_size(f_path):
        def count_lines_in_a_file(file_number, file_path):
            """Belirtilen dosyadaki toplam satır sayısını döner."""
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    satir = sum(1 for _ in file)
                    satir += 1  # Son satırın newline ile bitmemesi durumunda ekle
                    return satir
            except Exception as e:
                print(f"❗ Hata: {file_path} dosyasındaki satır sayısı hesaplanırken bir hata oluştu: {e}")
                return 0
        
        total_size = 0
        total_python_size = 0
        total_zip_size = 0
        total_HTML_size = 0
        total_md_size = 0
        file_count = 0
        py_file_count = 0  
        zip_file_count = 0
        HTML_file_count = 0
        md_file_count = 0
        py_line_count = 0
        HTML_line_count = 0
        md_line_count = 0
        excluded_file_count = 0
        excluded_dir_count = 0
        
        for dirpath, dirnames, filenames in os.walk(f_path, topdown=True):
            # Hariç tutulan klasörleri dirnames listesinden çıkar
            dirs_to_remove = []
            for dir_name in dirnames:
                if exclusion_manager.should_exclude_dir(dir_name):
                    dirs_to_remove.append(dir_name)
                    excluded_dir_count += 1
                    excluded_dir_path = os.path.join(dirpath, dir_name)
                    excluded_file_count += exclusion_manager.count_files_in_dir(excluded_dir_path)
            
            for d in dirs_to_remove:
                dirnames.remove(d)
            
            for file in filenames:
                file_path = os.path.join(dirpath, file)
                
                # Exclusion kontrolü
                if exclusion_manager.should_exclude_file(file):
                    excluded_file_count += 1
                    continue
                
                if os.path.isfile(file_path):
                    total_size += os.path.getsize(file_path)
                    file_count += 1
                if os.path.splitext(file)[1].lower() == ".py":
                    py_file_count += 1
                    py_line_count += count_lines_in_a_file(py_file_count, file_path)
                    total_python_size += os.path.getsize(file_path)
                if os.path.splitext(file)[1].lower() == ".zip":
                    zip_file_count += 1
                    total_zip_size += os.path.getsize(file_path)
                if (os.path.splitext(file)[1].lower() == ".html") or (os.path.splitext(file)[1].lower() == ".css"):
                    HTML_file_count += 1
                    HTML_line_count += count_lines_in_a_file(HTML_file_count, file_path)
                    total_HTML_size += os.path.getsize(file_path)
                if os.path.splitext(file)[1].lower() == ".md":
                    md_file_count += 1
                    md_line_count += count_lines_in_a_file(md_file_count, file_path)
                    total_md_size += os.path.getsize(file_path)
        
        return (total_size, total_python_size, total_HTML_size, file_count, py_file_count, 
                HTML_file_count, py_line_count, HTML_line_count, zip_file_count, total_zip_size, 
                HTML_file_count, total_HTML_size, excluded_file_count, excluded_dir_count,
                md_file_count, total_md_size, md_line_count)

    print(f"🔧 DEBUG: '{folder_path}' Klasör özellikleri hesaplanıyor...")
    print(f"🔧 DEBUG: Global exclusion list: {exclusion_manager.raw_patterns}")
    
    (folder_size, total_python_size, total_HTML_size, file_count, py_file_count, 
     HTML_file_count, py_line_count, HTML_line_count, zip_file_count, total_zip_size, 
     _, _, excluded_file_count, excluded_dir_count,
     md_file_count, total_md_size, md_line_count) = calculate_folder_size(folder_path)
    
    result_HTML = f"HTML Dosya Sayısı: {HTML_file_count:,}\nToplam HTML Boyutu: {format_file_size(total_HTML_size)}\n" + \
            f"Toplam HTML Satır Sayısı: {HTML_line_count:,}" if HTML_file_count > 0 else ""

    result_MD = f"MD Dosya Sayısı: {md_file_count:,}\nToplam MD Boyutu: {format_file_size(total_md_size)}\n" + \
            f"Toplam MD Satır Sayısı: {md_line_count:,}" if md_file_count > 0 else ""
    if result_HTML and result_MD:
        result_HTML += "\n\n"
    
    result_ZIP = f"ZIP Dosya Sayısı: {zip_file_count:,}\nToplam ZIP Boyutu: {format_file_size(total_zip_size)}\n\n" if zip_file_count > 0 else ""

    # Hariç tutulan öğeler bilgisi
    exclusion_info = ""
    if excluded_file_count > 0 or excluded_dir_count > 0:
        exclusion_info = f"\n\n--- Hariç Tutulanlar ---\nKlasör: {excluded_dir_count:,}\nDosya: {excluded_file_count:,}\n"

    sonuc = f"Klasör: {folder_path}\n\n" + \
             f"Dosya Sayısı: {file_count:,}\nToplam Klasör Boyutu: {format_file_size(folder_size)}\n\n" + \
             f"Python Dosyası Sayısı: {py_file_count:,}\nToplam Python Boyutu: {format_file_size(total_python_size)}\n" + \
             f"Toplam Python Kod Satırı: {py_line_count:,}\n\n" + \
             f"{result_ZIP}" + \
             f"{result_HTML}" + \
             f"{result_MD}" + \
             f"{exclusion_info}"

    messagebox.showinfo("Klasör Özellikleri", sonuc)


def open_window_settings_dialog(app):
    """Pencere geometrisi ayarlarını yönetmek için pencere açar."""
    settings_win = tk.Toplevel(app)
    settings_win.title("Pencere Ayarları")
    settings_win.geometry("400x300")
    settings_win.transient(app)

    # Geometriyi yükle veya ortala
    app.load_or_center_window("window_settings", settings_win, 400, 300)
    
    def close_settings():
        geom = settings_win.winfo_geometry()
        app.db.save_window_geometry("window_settings", geom)
        settings_win.destroy()

    main_frame = ttk.Frame(settings_win, padding="10")
    settings_win.grab_set()
    settings_win.focus_set()
    settings_win.protocol("WM_DELETE_WINDOW", close_settings)
    main_frame.pack(expand=True, fill=tk.BOTH)
    main_frame.rowconfigure(1, weight=1)
    main_frame.columnconfigure(0, weight=1)

    ttk.Label(main_frame, text="Boyutu ve konumu sıfırlanacak pencereyi seçin:").grid(row=0, column=0, columnspan=2, pady=(0, 5), sticky='w')
    window_map = {
        "main": "Ana Pencere",
        "history": "Geçmiş İşlemler",
        "themes": "Tema Yönetimi",
        "window_settings": "Pencere Ayarları", 
        "search_results": "Dosya Arama Sonuçları",
        "word_search_results": "Kelime Arama Sonuçları",
        "zip_contents": "ZIP Dosyası İçeriği",
        "history_stats": "Geçmiş İstatistikleri", 
        "python_analyzer": "Python Analiz Penceresi",
        "dependency_analyzer": "Dependency Analiz Penceresi",
        "help": "Yardım Penceresi",
        "project_main_files": "Metod Analizi: Proje Ana Dosyaları",
        "excluded_methods": "Metod Analizi: Hariç Tutulan Metodlar",
        "method_occurrences": "Metod Analizi: Metodların Geçişleri",
        "method_analysis": "Metod Analizi: Detaylı Metod Analizi",
        "python_editor": "Python Editörü"
    }
    name_to_key_map = {v: k for k, v in window_map.items()}

    listbox = tk.Listbox(main_frame, exportselection=False)
    listbox.grid(row=1, column=0, padx=(0, 5), sticky='nsew')
    scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=listbox.yview)
    listbox.config(yscrollcommand=scrollbar.set)
    scrollbar.grid(row=1, column=1, sticky='ns')

    for display_name in window_map.values():
        listbox.insert(tk.END, display_name)

    def reset_selected_geometry():
        selected_indices = listbox.curselection()
        if not selected_indices:
            messagebox.showwarning("Seçim Yok", "Lütfen sıfırlamak için bir pencere seçin.", parent=settings_win)
            return
        selected_name = listbox.get(selected_indices[0])
        window_key = name_to_key_map.get(selected_name)
        if window_key:
            app.db.delete_window_geometry(window_key)
            messagebox.showinfo("Başarılı", f"'{selected_name}' için kaydedilmiş boyut ve konum sıfırlandı.\nPencere bir sonraki açılışta varsayılan ayarlarla gösterilecek.", parent=settings_win)

    button_frame = ttk.Frame(main_frame)
    button_frame.grid(row=2, column=0, columnspan=2, pady=(10, 0), sticky='e')

    reset_button = ttk.Button(button_frame, text="Seçili Pencereyi Sıfırla", command=reset_selected_geometry)
    reset_button.pack(side=tk.LEFT, padx=(0, 10))

    close_button = ttk.Button(button_frame, text="Kapat", command=close_settings)
    close_button.pack(side=tk.LEFT)

    settings_win.bind("<Escape>", lambda e: close_settings())
    app.wait_window(settings_win)


def apply_saved_sash_position(app, manage_visibility=True):
    """Kaydedilmiş PanedWindow splitter konumunu uygular."""
    if not hasattr(app, 'paned_window') or not app.paned_window:
        print("❗ UYARI: _apply_saved_sash_position çağrıldı ancak paned_window mevcut değil.")
        return

    if manage_visibility:
        favorites_visible_setting = app.db.get_setting("favorites_panel_visible", "0") == "1"
        is_fav_pane_currently_in_panes = False
        if app.favorites_pane and app.paned_window.winfo_exists():
            try:
                is_fav_pane_currently_in_panes = str(app.favorites_pane) in app.paned_window.panes()
            except (tk.TclError, AttributeError):
                pass

        if favorites_visible_setting and not is_fav_pane_currently_in_panes:
            if app.favorites_pane:
                try:
                    app.paned_window.add(app.favorites_pane, weight=1)
                    app.favorites_manager._populate_favorites_list()
                except tk.TclError as e_add:
                    if "already managed" in str(e_add).lower() or "already added" in str(e_add).lower():
                        print(f"🔸 BİLGİ: _apply_saved_sash_position: Favori paneli zaten ekli/yönetiliyor: {e_add}")
                    else:
                        print(f"❗ HATA: _apply_saved_sash_position: Favori paneli eklenirken TclError: {e_add}")
        elif not favorites_visible_setting and is_fav_pane_currently_in_panes:
            if app.favorites_pane:
                try:
                    app.paned_window.forget(app.favorites_pane)
                except tk.TclError as e_forget:
                    print(f"❗ HATA: _apply_saved_sash_position içinde favori paneli kaldırılırken: {e_forget}")

    try:
        app.paned_window.update_idletasks()
    except (tk.TclError, AttributeError) as e_update:
        print(f"❗ UYARI: _apply_saved_sash_position içinde paned_window.update_idletasks() hatası: {e_update}")
        return

    saved_sashes_json = app.db.get_setting("main_paned_window_sashes")
    if saved_sashes_json:
        try:
            sash_info = json.loads(saved_sashes_json)
            if isinstance(sash_info, dict):
                app.after(10, lambda: apply_sash_positions_after_delay(app, sash_info))
                return
        except (ValueError, json.JSONDecodeError) as e_json:
            print(f"❗ HATA: Kayıtlı PanedWindow konumları JSON olarak çözümlenemedi ({saved_sashes_json}): {e_json}")
        except Exception as e_general_apply:
            print(f"❗ HATA: Kayıtlı PanedWindow konumları ({saved_sashes_json}) uygulanırken genel hata: {e_general_apply}")


def apply_sash_positions_after_delay(app, sash_info):
    """Kısa bir gecikmeden sonra sash pozisyonlarını uygular."""
    if not hasattr(app, 'paned_window') or not app.paned_window or not app.paned_window.winfo_exists():
        print("❗ UYARI: _apply_sash_positions_after_delay çağrıldı ancak paned_window mevcut değil.")
        return

    try:
        app.paned_window.update_idletasks()

        if "pos0" in sash_info:
            try:
                app.paned_window.sashpos(0, int(sash_info["pos0"]))
                applied_pos0 = sash_info['pos0']
                app.paned_window.update_idletasks() 
                current_sash0_val = app.paned_window.sashpos(0)
                if int(current_sash0_val) != int(applied_pos0):
                    print(f"❗ UYARI: sashpos(0) ayarlanan ({applied_pos0}) ve okunan ({current_sash0_val}) değerler farklı!")
            except (tk.TclError, AttributeError, IndexError) as e_sp0:
                print(f"❗ UYARI: Kayıtlı PanedWindow.sashpos(0) uygulanamadı: {type(e_sp0).__name__} - {e_sp0}")

        is_fav_pane_actually_in_panes_now = False
        if app.favorites_pane and app.paned_window.winfo_exists():
            try:
                is_fav_pane_actually_in_panes_now = str(app.favorites_pane) in app.paned_window.panes()
            except (tk.TclError, AttributeError):
                pass

        if "pos1" in sash_info and is_fav_pane_actually_in_panes_now:
            try:
                app.paned_window.sashpos(1, int(sash_info["pos1"]))
                applied_pos1 = sash_info['pos1']
                app.paned_window.update_idletasks() 
                current_sash0_after_pos1 = app.paned_window.sashpos(0)
                current_sash1_val = app.paned_window.sashpos(1)
                if int(current_sash1_val) != int(applied_pos1) and int(current_sash0_after_pos1) != 0 :
                    print(f"❗ UYARI: sashpos(1) ayarlanan ({applied_pos1}) ve okunan ({current_sash1_val}) değerler farklı!")
                if int(current_sash0_after_pos1) == 0 and int(sash_info.get("pos0", -1)) != 0 :
                    print(f"❗ UYARI: sashpos(1) ayarlandıktan sonra sashpos(0) SIFIR oldu! (Ayarlanan ilk pos0: {sash_info.get('pos0')})")
            except (tk.TclError, AttributeError, IndexError) as e_sp1:
                print(f"❗ UYARI: Kayıtlı PanedWindow.sashpos(1) uygulanamadı (favoriler görünürken): {type(e_sp1).__name__} - {e_sp1}")
        elif "pos1" in sash_info and not is_fav_pane_actually_in_panes_now:
            print(f"🔸 BİLGİ: Kayıtlı pos1 ({sash_info.get('pos1')}) var ama favori paneli şu anda görünür değil, bu yüzden uygulanmadı.")
    except Exception as e_general_apply:
        print(f"❗ HATA: Kayıtlı PanedWindow konumları ({sash_info}) uygulanırken genel hata: {e_general_apply}")


def sort_file_list_by_column(app, column_id):
    """Dosya listesini belirtilen sütuna göre sıralar."""
    if not hasattr(app, 'file_list') or not app.file_list.winfo_exists():
        return

    # 1. Sıralama düzenini belirle
    if app.file_list_sort_column == column_id:
        app.file_list_sort_order_asc = not app.file_list_sort_order_asc
    else:
        app.file_list_sort_order_asc = True
    app.file_list_sort_column = column_id

    # 2. Treeview'den verileri al
    items_data = []
    for item_id_str in app.file_list.get_children(''):
        item_info = app.file_list.item(item_id_str)
        items_data.append({
            'text': item_info['text'],
            'values': item_info['values'],
            'image': item_info['image'],
            'tags': item_info['tags']
        })

    # 3. Sıralama anahtar fonksiyonunu tanımla
    def get_sort_key(item):
        if column_id == "#0":  # Dosya Adı
            return item.get('text', '').lower()
        elif column_id == "description": # Açıklama
            desc = item['values'][0] if item.get('values') and len(item['values']) > 0 else ""
            return desc.lower() if desc else ""
        elif column_id == "date_modified": # Değiştirme Tarihi
            date_str = item['values'][1] if item.get('values') and len(item['values']) > 1 else "N/A"
            if date_str == "N/A":
                return "" if app.file_list_sort_order_asc else "~~~~~~~~~~~~~~~~~"
            return date_str
        return item.get('text', '').lower()

    # 4. Sırala
    items_data.sort(key=get_sort_key, reverse=not app.file_list_sort_order_asc)

    # 5. Yeniden doldur
    for item_id_old in app.file_list.get_children(''):
        app.file_list.delete(item_id_old)

    for data in items_data:
        app.file_list.insert('', tk.END, text=data['text'], values=data['values'], image=data['image'], tags=data['tags'])

    update_file_list_header_indicators(app)


def update_file_list_header_indicators(app):
    """Dosya listesi başlıklarındaki sıralama göstergelerini günceller."""
    if not hasattr(app, 'file_list') or not app.file_list.winfo_exists():
        return
    headers_config = {"#0": "Dosya Adı", "description": "Açıklama", "date_modified": "Değiştirme Tarihi"}
    for col_id_key, base_text in headers_config.items():
        text_to_display = base_text
        if col_id_key == app.file_list_sort_column:
            text_to_display += " ▲" if app.file_list_sort_order_asc else " ▼"
        try:
            app.file_list.heading(col_id_key, text=text_to_display)
        except tk.TclError:
            pass

