import os
import ast
import tkinter as tk
from tkinter import ttk
from pm_python_editor import PythonEditor
from pm_method_core import MethodVisitor, is_excluded_method, get_exclusion_reason, search_method_in_file


def show_method_occurrences_dialog(app, method_name, method_occurrences, project_files, search_method_in_file_func=None):
    """Belirtilen metodun geçtiği tüm yerleri gösteren pencere açar."""
    print(f"🔍 '{method_name}' metodunun geçtiği yerler gösteriliyor...")
    
    occurrences_window = tk.Toplevel(app)
    occurrences_window.title(f"'{method_name}' Metodunun Geçtiği Yerler")
    
    # Pencere boyut ve pozisyon ayarları
    app.load_or_center_window("method_occurrences", occurrences_window, 1000, 600)
    
    occurrences_window.transient(app)
    occurrences_window.grab_set()
    occurrences_window.focus_set()
    
    # Ana frame
    main_frame = ttk.Frame(occurrences_window, padding="10")
    main_frame.pack(expand=True, fill=tk.BOTH)
    
    # Başlık
    title_label = ttk.Label(main_frame, 
                           text=f"'{method_name}' metodunun projedeki tüm geçişleri:",
                           font=("Arial", 12, "bold"))
    title_label.pack(pady=(0, 10))
    
    # Set'ten listeye çevir ve sırala
    occurrences_set = method_occurrences.get(method_name, set())
    occurrences = [{'file': occ[0], 'line': occ[1], 'context': occ[2]} 
                  for occ in occurrences_set]
    
    # İstatistik bilgisi
    unique_files = set(occ['file'] for occ in occurrences)
    base_proj_dir = os.path.dirname(project_files[0]) if project_files else os.getcwd()
    stats_label = ttk.Label(main_frame, 
                           text=f"Toplam {len(occurrences)} benzersiz geçiş bulundu, {len(unique_files)} farklı dosyada",
                           font=("Arial", 10, "italic"))
    stats_label.pack(pady=(0, 10))
    
    tree_frame = ttk.Frame(main_frame)
    tree_frame.pack(expand=True, fill=tk.BOTH)
    
    # Treeview oluştur
    columns = ("Dosya", "Satır", "İçerik")
    tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
    
    tree.heading("Dosya", text="Dosya")
    tree.heading("Satır", text="Satır No")
    tree.heading("İçerik", text="Kod İçeriği")
    
    tree.column("Dosya", width=250)
    tree.column("Satır", width=80)
    tree.column("İçerik", width=500)
    
    # Çift tık ile dosyayı açma özelliği
    def on_tree_double_click(event):
        selection = tree.selection()
        if selection:
            item = selection[0]
            values = tree.item(item, "values")
            if len(values) >= 2 and values[0] and values[1]:
                relative_path = values[0]
                line_number = values[1]
                
                # Tam dosya yolunu bul
                for occ in occurrences:
                    if os.path.relpath(occ['file'], base_proj_dir) == relative_path:
                        try:
                            occurrences_window.grab_release()
                            editor = PythonEditor(app, occ['file'], read_only=False)
                            try:
                                editor.open_file_at_line(occ['file'], line_number)                
                            except ValueError:
                                print(f"    HATA: Satır numarası parse edilemedi: {line_number}")

                            editor.window.deiconify()
                            editor.window.attributes('-topmost', True)
                            editor.window.focus_force()
                            editor.window.after(100, lambda: editor.window.attributes('-topmost', False))
                                
                            print(f"📂 {occ['file']} dosyası açıldı (Satır: {line_number})")
                            break
                            
                        except Exception as e:
                            print(f"❗ Dosya açılamadı: {e}")
    
    tree.bind("<Double-1>", on_tree_double_click)
    
    # Scrollbar
    scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    
    # Pack
    tree.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    # Veri ekle
    if occurrences:
        occurrences_sorted = sorted(occurrences, key=lambda x: (os.path.basename(x['file']), x['line']))
        print(f"🔍 '{method_name}' metodu {len(occurrences_sorted)} benzersiz yerde bulundu")
        for occurrence in occurrences_sorted:
            relative_path = os.path.relpath(occurrence['file'], base_proj_dir)
            context = occurrence['context']
            if len(context) > 100:
                context = context[:100] + "..."
            
            tree.insert("", tk.END, values=(
                relative_path,
                occurrence['line'],
                context
            ))
    else:
        tree.insert("", tk.END, values=("", "", f"'{method_name}' metodu hiçbir yerde kullanılmamış"))
    
    # Butonlar frame
    buttons_frame = ttk.Frame(main_frame)
    buttons_frame.pack(pady=(10, 0), fill=tk.X)
    
    info_button_label = ttk.Label(buttons_frame, 
                                 text="💡 İpucu: Dosyayı açmak için satıra çift tıklayın",
                                 font=("Arial", 8, "italic"))
    info_button_label.pack(side=tk.LEFT)
    
    def refresh_search():
        nonlocal occurrences
        method_occurrences[method_name] = set()
        
        search_func = search_method_in_file_func or search_method_in_file
        for py_file in project_files:
            found = search_func(method_name, py_file)
            for item in found:
                method_occurrences[method_name].add(item)
        
        tree.delete(*tree.get_children())
        occurrences_set_refreshed = method_occurrences.get(method_name, set())
        occurrences = [{'file': occ[0], 'line': occ[1], 'context': occ[2]} 
                      for occ in occurrences_set_refreshed]
        
        if occurrences:
            occurrences_sorted = sorted(occurrences, key=lambda x: (os.path.basename(x['file']), x['line']))
            for occurrence in occurrences_sorted:
                rel_path = os.path.relpath(occurrence['file'], base_proj_dir)
                ctx = occurrence['context'][:100] + "..." if len(occurrence['context']) > 100 else occurrence['context']
                tree.insert("", tk.END, values=(rel_path, occurrence['line'], ctx))
        else:
            tree.insert("", tk.END, values=("", "", f"'{method_name}' metodu hiçbir yerde kullanılmamış"))
    
    # Yenile butonu
    refresh_button = ttk.Button(buttons_frame, text="🔄 Yeniden Ara", command=refresh_search)
    refresh_button.pack(side=tk.RIGHT, padx=(10, 0))
    
    # Kapat düğmesi
    def on_close():
        geom = occurrences_window.winfo_geometry()            
        app.db.save_window_geometry("method_occurrences", geom)
        occurrences_window.destroy()
    
    close_button = ttk.Button(buttons_frame, text="Kapat", command=on_close)
    close_button.pack(side=tk.RIGHT, padx=(10, 0))
    
    occurrences_window.protocol("WM_DELETE_WINDOW", on_close)
    occurrences_window.bind("<Escape>", lambda e: on_close())


def show_project_main_files_dialog(app, current_file_path, find_project_main_files_func, on_select_main_file=None):
    """Projedeki tüm ana dosyaları gösteren pencere açar."""
    project_dir = os.path.dirname(current_file_path)
    main_files = find_project_main_files_func(project_dir)
    
    main_files_window = tk.Toplevel(app)
    main_files_window.title("Projedeki Ana Dosyalar")
    
    # Pencere boyut ve pozisyon ayarları
    app.load_or_center_window("project_main_files", main_files_window, 800, 500)

    main_files_window.transient(app)
    main_files_window.grab_set()
    main_files_window.focus_set()
    
    # Ana frame
    main_frame = ttk.Frame(main_files_window, padding="10")
    main_frame.pack(expand=True, fill=tk.BOTH)
    
    # Başlık
    title_label = ttk.Label(main_frame, 
                           text="Projedeki Potansiyel Ana Dosyalar:",
                           font=("Arial", 12, "bold"))
    title_label.pack(pady=(0, 10))
    
    tree_frame = ttk.Frame(main_frame)
    tree_frame.pack(expand=True, fill=tk.BOTH)

    # Treeview oluştur
    columns = ("Dosya Adı", "Yol", "Ana Dosya Olma Nedeni")
    tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
    
    tree.heading("Dosya Adı", text="Dosya Adı")
    tree.heading("Yol", text="Dosya Yolu")
    tree.heading("Ana Dosya Olma Nedeni", text="Tespit Nedeni")
    
    tree.column("Dosya Adı", width=150)
    tree.column("Yol", width=300)
    tree.column("Ana Dosya Olma Nedeni", width=250)
    
    # Çift tık ile analiz et
    def on_double_click(event):
        selection = tree.selection()
        if selection:
            item = selection[0]
            file_name = tree.item(item, "values")[0]
            
            for main_file in main_files:
                if os.path.basename(main_file['path']) == file_name:
                    main_files_window.destroy()
                    if on_select_main_file:
                        on_select_main_file(main_file['path'])
                    break
    
    tree.bind("<Double-1>", on_double_click)
    
    # Scrollbar
    scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    
    # Pack
    tree.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    # Veri ekle
    if main_files:
        for main_file in main_files:
            if main_file['path'] == current_file_path:
                item_id = tree.insert("", tk.END, values=(
                    f"👑 {main_file['name']} (Mevcut)",
                    os.path.relpath(main_file['path'], project_dir),
                    main_file['reason']
                ))
                tree.selection_set(item_id)
                tree.focus(item_id)
            else:
                tree.insert("", tk.END, values=(
                    main_file['name'],
                    os.path.relpath(main_file['path'], project_dir),
                    main_file['reason']
                ))
    else:
        tree.insert("", tk.END, values=("Ana dosya bulunamadı", "", "Hiçbir dosyada ana dosya kalıbı tespit edilmedi"))
    
    info_label = ttk.Label(main_frame, 
                          text="💡 İpucu: Başka bir ana dosyayı analiz etmek için çift tıklayın",
                          font=("Arial", 8, "italic"))
    info_label.pack(pady=(10, 0))
    
    def on_close():
        geom = main_files_window.winfo_geometry()
        app.db.save_window_geometry("project_main_files", geom)
        main_files_window.destroy()
    
    close_button = ttk.Button(main_frame, text="Kapat", command=on_close)
    close_button.pack(pady=(10, 0))
    
    main_files_window.protocol("WM_DELETE_WINDOW", on_close)
    main_files_window.bind("<Escape>", lambda e: on_close())


def show_excluded_methods_dialog(app, analyzed_files, is_excluded_func=None, get_exclusion_reason_func=None):
    """Hariç tutulan metodları gösteren pencere açar."""
    excluded_window = tk.Toplevel(app)
    excluded_window.title("Hariç Tutulan Metodlar")
    
    app.load_or_center_window("excluded_methods", excluded_window, 800, 600)

    excluded_window.transient(app)
    excluded_window.grab_set()
    excluded_window.focus_set()
    
    main_frame = ttk.Frame(excluded_window, padding="10")
    main_frame.pack(expand=True, fill=tk.BOTH)
    
    title_label = ttk.Label(main_frame, 
                           text="Analizden Hariç Tutulan Standart Metodlar:",
                           font=("Arial", 12, "bold"))
    title_label.pack(pady=(0, 10))

    tree_frame = ttk.Frame(main_frame)
    tree_frame.pack(expand=True, fill=tk.BOTH)        

    columns = ("Metod Adı", "Dosya", "Satır", "Sınıf", "Hariç Tutulma Nedeni")
    tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
    
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=150)
    
    scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    
    tree.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    check_excluded = is_excluded_func or is_excluded_method
    check_reason = get_exclusion_reason_func or get_exclusion_reason
    
    for py_file in analyzed_files:
        try:
            with open(py_file, 'r', encoding='utf-8-sig') as f:
                content = f.read()
            
            tree_ast = ast.parse(content)
            visitor = MethodVisitor(py_file)
            visitor.visit(tree_ast)
            
            for method_info in visitor.methods:
                if check_excluded(method_info['name'], method_info):
                    reason = check_reason(method_info['name'], method_info)
                    tree.insert("", tk.END, values=(
                        method_info['name'],
                        os.path.basename(method_info['file']),
                        method_info['line'],
                        method_info['class'] or "Global",
                        reason
                    ))
        except Exception:
            continue
    
    def on_close():
        geom = excluded_window.winfo_geometry()
        app.db.save_window_geometry("excluded_methods", geom)
        excluded_window.destroy()
    
    close_button = ttk.Button(main_frame, text="Kapat", command=on_close)
    close_button.pack(pady=(10, 0))
    
    excluded_window.protocol("WM_DELETE_WINDOW", on_close)
    excluded_window.bind("<Escape>", lambda e: on_close())

