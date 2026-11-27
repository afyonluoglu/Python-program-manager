import ast
import os
import tkinter as tk
from tkinter import ttk
from collections import defaultdict
from pm_python_editor import PythonEditor

from pm_method_core import (
    MethodVisitor,
    EXCLUDED_METHODS,
    is_excluded_method,
    get_exclusion_reason,
    is_method_usage,
    search_method_in_file,
    find_project_python_files,
    resolve_local_import,
    find_local_imports,
    is_main_file,
    find_project_main_files,
)
from pm_method_dialogs import (
    show_method_occurrences_dialog,
    show_project_main_files_dialog,
    show_excluded_methods_dialog,
)

__all__ = ['MethodAnalyzer', 'MethodVisitor']


class MethodAnalyzer:
    def __init__(self, app_instance):
        self.app = app_instance
        self.methods_by_name = defaultdict(list)
        self.method_calls = set()
        self.all_methods = []
        self.unused_methods = []
        self.method_occurrences = defaultdict(set)
        self.project_files = []
        self.analyzed_files = set()
        self.excluded_methods = set(EXCLUDED_METHODS)
    
    def _is_excluded_method(self, method_name, method_info=None):
        """Metodun analiz dışında bırakılıp bırakılmayacağını kontrol eder."""
        return is_excluded_method(method_name, method_info, self.excluded_methods)
    
    def _get_exclusion_reason(self, method_name, method_info=None):
        """Metodun neden hariç tutulduğunun açıklamasını döndürür."""
        return get_exclusion_reason(method_name, method_info, self.excluded_methods)
    
    def analyze_file(self, file_path):
        """Belirtilen Python dosyasını ve import zincirini analiz eder."""
        try:
            # Önce tüm verileri temizle
            self._reset_analysis_data()
            
            print(f"🔍 Analiz başlıyor: {os.path.basename(file_path)}")
            
            # Ana dosyayı analiz et
            self._analyze_single_file(file_path)
            self.analyzed_files.add(file_path)

            print(f"   DEBUG: analyzed files: {self.analyzed_files}")
            
            # Import zincirini recursive olarak bul
            print(f"📁 Import zinciri takip ediliyor...")
            imported_files = self._find_local_imports(file_path)
            
            print(f"🔍 Toplam {len(imported_files)} import dosyası bulundu:")
            for index, imported_file in enumerate(imported_files, start=1):
                print(f"     {index}. {os.path.relpath(imported_file, os.path.dirname(file_path))}")
            
            # Import edilen dosyaları analiz et
            for imported_file in imported_files:
                if imported_file not in self.analyzed_files and os.path.exists(imported_file):
                    self._analyze_single_file(imported_file)
                    self.analyzed_files.add(imported_file)
        
            # Analiz edilen dosyaları project_files listesine ekle
            self.project_files = list(self.analyzed_files)
            
            print(f"✅ Toplam {len(self.analyzed_files)} dosya analiz edildi")
            print(f"📊 Toplam {len(self.all_methods)} metod bulundu")
            
            # Kullanılmayan metodları tespit et
            self._find_unused_methods()
            
            # Analiz edilen dosyalarda metod geçişlerini ara
            self._search_method_occurrences_in_analyzed_files()
            
        except Exception as e:
            print(f"❗ HATA: Dosya analizi sırasında hata: {e}")
    
    def _reset_analysis_data(self):
        """Analiz verilerini sıfırla."""
        self.methods_by_name = defaultdict(list)
        self.method_calls = set()
        self.all_methods = []
        self.unused_methods = []
        self.method_occurrences = defaultdict(set)
        self.analyzed_files = set()
    
    def _find_project_python_files(self, project_dir):
        """Proje klasöründeki tüm Python dosyalarını bulur."""
        self.project_files = find_project_python_files(project_dir)
        print(f"🔍 Toplam {len(self.project_files)} Python dosyası bulundu")
    
    def _analyze_single_file(self, file_path):
        """Tek bir Python dosyasını analiz eder."""
        try:
            # utf-8-sig: BOM karakterini otomatik olarak kaldırır
            with open(file_path, 'r', encoding='utf-8-sig') as f:
                content = f.read()
            
            tree = ast.parse(content)
            visitor = MethodVisitor(file_path)
            visitor.visit(tree)
            
            # Metodları topla (excluded olanları filtrele)
            for method_info in visitor.methods:
                method_name = method_info['name']
                
                # Excluded method kontrolü
                if not self._is_excluded_method(method_name, method_info):
                    self.methods_by_name[method_name].append(method_info)
                    self.all_methods.append(method_info)
                else:
                    print(f"   ⏭️  Excluded: {method_name} ({'in ' + method_info['class'] if method_info['class'] else 'global'})")
            
            # Metod çağrılarını topla (excluded olanları da dahil et)
            self.method_calls.update(visitor.method_calls)
            
        except Exception as e:
            print(f"❗ UYARI: {file_path} dosyası analiz edilemedi: {e}")
    
    def _search_method_occurrences_in_project(self):
        """Projedeki tüm Python dosyalarında metod geçişlerini arar."""
        print("🔍 Metod geçişleri aranıyor...")
        for method_info in self.all_methods:
            method_name = method_info['name']
            for py_file in self.project_files:
                self._search_method_in_file(method_name, py_file)
    
    def _search_method_occurrences_in_analyzed_files(self):
        """Analiz edilen dosyalarda metod geçişlerini arar."""
        print("🔍 Metod geçişleri aranıyor...")
        for method_info in self.all_methods:
            method_name = method_info['name']
            for py_file in self.analyzed_files:
                self._search_method_in_file(method_name, py_file)
    
    def _search_method_in_file(self, method_name, file_path):
        """Belirtilen dosyada metod ismini arar."""
        found = search_method_in_file(method_name, file_path)
        for item in found:
            self.method_occurrences[method_name].add(item)
    
    def _is_method_usage(self, line, method_name):
        """Satırda metodun gerçekten kullanılıp kullanılmadığını kontrol eder."""
        return is_method_usage(line, method_name)
    
    def _find_local_imports(self, file_path, visited_files=None, base_dir=None):
        """Dosyanın import ettiği yerel Python dosyalarını recursive olarak bulur."""
        return find_local_imports(file_path, visited_files, base_dir)
    
    def _resolve_local_import(self, module_name, file_dir, base_dir):
        """Import adını dosya yoluna çevirir."""
        return resolve_local_import(module_name, file_dir, base_dir)
    
    def _find_unused_methods(self):
        """Tanımlı olduğu halde kullanılmayan metodları bulur."""
        self.unused_methods = []
        for method_info in self.all_methods:
            method_name = method_info['name']
            if not self._is_excluded_method(method_name, method_info):
                if method_name not in self.method_calls:
                    self.unused_methods.append(method_info)
    
    def get_duplicate_methods(self):
        """Aynı isimli metodları döndürür."""
        duplicates = []
        for method_name, methods in self.methods_by_name.items():
            if len(methods) > 1:
                duplicates.extend(methods)
        return duplicates
    
    def show_method_occurrences(self, method_name, highlight_file=None):
        """Belirtilen metodun geçtiği tüm yerleri gösteren pencere açar."""
        show_method_occurrences_dialog(
            self.app,
            method_name,
            self.method_occurrences,
            self.project_files,
            self._search_method_in_file
        )

    def _refresh_method_search(self, method_name, tree):
        """Metod aramasını yeniler (uyumluluk köprüsü)."""
        self.method_occurrences[method_name] = set()
        for py_file in self.project_files:
            self._search_method_in_file(method_name, py_file)
        
        tree.delete(*tree.get_children())
        occurrences_set = self.method_occurrences.get(method_name, set())
        occurrences = [{'file': occ[0], 'line': occ[1], 'context': occ[2]} 
                      for occ in occurrences_set]
        
        if occurrences:
            occurrences_sorted = sorted(occurrences, key=lambda x: (os.path.basename(x['file']), x['line']))
            for occurrence in occurrences_sorted:
                relative_path = os.path.relpath(occurrence['file'], os.path.dirname(self.project_files[0]))
                context = occurrence['context'][:100] + "..." if len(occurrence['context']) > 100 else occurrence['context']
                tree.insert("", tk.END, values=(relative_path, occurrence['line'], context))
        else:
            tree.insert("", tk.END, values=("", "", f"'{method_name}' metodu hiçbir yerde kullanılmamış"))

    def _is_main_file(self, file_path):
        """Dosyanın projenin ana dosyası olup olmadığını kontrol eder."""
        return is_main_file(file_path)
    
    def _find_project_main_files(self, project_dir):
        """Projedeki potansiyel ana dosyaları bulur."""
        return find_project_main_files(project_dir)
    
    def show_analysis_window(self, file_path):
        """Analiz sonuçlarını gösteren pencereyi açar."""
        # Ana dosya kontrolü
        is_main, main_reason = self._is_main_file(file_path)
        
        # Önce analizi yap
        self.analyze_file(file_path)
        
        # Pencereyi oluştur
        self.analysis_window = tk.Toplevel(self.app)
        self.analysis_window.title(f"Python Metod Kontrolü - {os.path.basename(file_path)}")
        
        # Pencere boyut ve pozisyon ayarları 
        self.app.load_or_center_window("method_analysis", self.analysis_window, 1200, 800)

        self.analysis_window.transient(self.app)
        self.analysis_window.grab_set()
        self.analysis_window.focus_set()
        
        # Ana frame
        main_frame = ttk.Frame(self.analysis_window, padding="10")
        main_frame.pack(expand=True, fill=tk.BOTH)
        
        # Dosya türü bilgisi
        file_type_frame = ttk.Frame(main_frame)
        file_type_frame.pack(fill=tk.X, pady=(0, 10))
        
        if is_main:
            file_type_label = ttk.Label(file_type_frame, 
                                       text=f"🚀 Ana Dosya: {main_reason}",
                                       font=("Arial", 10, "bold"),
                                       foreground="darkgreen")
        else:
            file_type_label = ttk.Label(file_type_frame, 
                                       text=f"📄 Modül Dosyası: {main_reason}",
                                       font=("Arial", 10),
                                       foreground="darkblue")
        file_type_label.pack(side=tk.LEFT)
        
        # Ana dosyaları göster butonu
        show_main_files_button = ttk.Button(file_type_frame, 
                                           text="🔍 Projedeki Ana Dosyaları Göster",
                                           command=lambda: self._show_project_main_files(file_path))
        show_main_files_button.pack(side=tk.RIGHT)
        
        # Analiz bilgisi
        excluded_count = sum(1 for method in self.all_methods if self._is_excluded_method(method['name'], method))
        info_label = ttk.Label(main_frame, 
                              text=f"Analiz: {len(self.analyzed_files)} dosya, {len(self.all_methods)} metod " +
                                   f"({excluded_count} standart metod hariç tutuldu)",
                              font=("Arial", 10, "italic"))
        info_label.pack(pady=(0, 10))
        
        # Excluded metodları göster butonu
        show_excluded_button = ttk.Button(main_frame, text="🔍 Hariç Tutulan Metodları Göster",
                                         command=lambda: self._show_excluded_methods(file_path))
        show_excluded_button.pack(pady=(0, 10))
        
        # Notebook için sekmeler
        notebook = ttk.Notebook(main_frame)
        notebook.pack(expand=True, fill=tk.BOTH)
        
        # Sekmeler oluştur
        self._create_duplicate_methods_tab(notebook)
        self._create_unused_methods_tab(notebook)
        self._create_all_methods_tab(notebook)
        
        # Kapat düğmesi - pencere kapatılırken pozisyonu kaydet
        def on_close():
            geom = self.analysis_window.winfo_geometry()
            self.app.db.save_window_geometry("method_analysis", geom)
            self.analysis_window.destroy()
        
        close_button = ttk.Button(main_frame, text="Kapat", command=on_close)
        close_button.pack(pady=(10, 0))
        
        # ESC ve X butonu ile kapatma
        self.analysis_window.protocol("WM_DELETE_WINDOW", on_close)
        self.analysis_window.bind("<Escape>", lambda e: on_close())

    def _show_project_main_files(self, current_file_path):
        """Projedeki tüm ana dosyaları gösteren pencere açar."""
        show_project_main_files_dialog(
            self.app,
            current_file_path,
            self._find_project_main_files,
            on_select_main_file=lambda path: MethodAnalyzer(self.app).show_analysis_window(path)
        )

    def _show_excluded_methods(self, file_path):
        """Hariç tutulan metodları gösteren pencere açar."""
        show_excluded_methods_dialog(
            self.app,
            self.analyzed_files,
            self._is_excluded_method,
            self._get_exclusion_reason
        )

    def _create_duplicate_methods_tab(self, parent):
        """Aynı isimli metodlar sekmesi."""
        frame = ttk.Frame(parent)
        parent.add(frame, text="Aynı İsimli Metodlar")
        
        info_label = ttk.Label(frame, 
                              text="Çift tıklayarak metodun projedeki tüm geçişlerini görebilirsiniz, sağ tıklayarak metodu açabilirsiniz. \n Aynı isimli metodun farklı sınıflarda geçiyor olmasını dikkate alınız",
                              font=("Arial", 9, "italic"))
        info_label.pack(pady=(5, 10))
        
        columns = ("Metod Adı", "Dosya", "Satır", "Sınıf")
        tree = ttk.Treeview(frame, columns=columns, show="headings")
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=200)
        
        def on_double_click(event):
            selection = tree.selection()
            if selection:
                item = selection[0]
                method_name = tree.item(item, "values")[0]
                if method_name and method_name != "Aynı isimli metod bulunamadı":
                    self.show_method_occurrences(method_name)
        
        tree.bind("<Double-1>", on_double_click)
        
        def on_right_click(event):
            iid = tree.identify_row(event.y)
            if iid:
                tree.selection_set(iid)
                values = tree.item(iid, "values")
                method_name = values[0]
                file_name = values[1]
                line_number = values[2]
                
                file_path = None
                for method in self.get_duplicate_methods():
                    if (method['name'] == method_name and
                        os.path.basename(method['file']) == file_name and
                        str(method['line']) == str(line_number)):
                        file_path = method['file']
                        break
                if not file_path:
                    return

                menu = tk.Menu(tree, tearoff=0)
                def open_file():
                    try:
                        self.analysis_window.grab_release()
                        editor = PythonEditor(self.app, file_path, read_only=False)
                        editor.open_file_at_line(file_path, line_number)
                        editor.window.deiconify()
                        editor.window.attributes('-topmost', True)
                        editor.window.focus_force()
                        editor.window.after(100, lambda: editor.window.attributes('-topmost', False))
                    except Exception as e:
                        print(f"❗ Dosya açılamadı: {e}")
                menu.add_command(label=f"Bu Metodu Aç: {file_name}", command=open_file)
                menu.tk_popup(event.x_root, event.y_root)
        
        tree.bind("<Button-3>", on_right_click)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=(0, 5))
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        duplicates = self.get_duplicate_methods()
        if duplicates:
            for method in duplicates:
                tree.insert("", tk.END, values=(
                    method['name'],
                    os.path.basename(method['file']),
                    method['line'],
                    method['class'] or "Global"
                ))
        else:
            tree.insert("", tk.END, values=("Aynı isimli metod bulunamadı", "", "", ""))

    def _create_unused_methods_tab(self, parent):
        """Kullanılmayan metodlar sekmesi."""
        frame = ttk.Frame(parent)
        parent.add(frame, text="Kullanılmayan Metodlar")
        
        info_label = ttk.Label(frame, 
                              text="Çift tıklayarak metodun geçtiği tüm yerleri görebilirsiniz",
                              font=("Arial", 9, "italic"))
        info_label.pack(pady=(5, 10))
        
        columns = ("Metod Adı", "Dosya", "Satır", "Sınıf")
        tree = ttk.Treeview(frame, columns=columns, show="headings")
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=200)
        
        def on_double_click(event):
            selection = tree.selection()
            if selection:
                item = selection[0]
                method_name = tree.item(item, "values")[0]
                if method_name and method_name != "Kullanılmayan metod bulunamadı":
                    self.show_method_occurrences(method_name)
        
        tree.bind("<Double-1>", on_double_click)
        
        def on_right_click(event):
            iid = tree.identify_row(event.y)
            if iid:
                tree.selection_set(iid)
                values = tree.item(iid, "values")
                method_name = values[0]
                file_name = values[1]
                line_number = values[2]
                
                file_path = None
                for method in self.unused_methods:
                    if (method['name'] == method_name and
                        os.path.basename(method['file']) == file_name and
                        str(method['line']) == str(line_number)):
                        file_path = method['file']
                        break
                if not file_path:
                    return

                menu = tk.Menu(tree, tearoff=0)
                def open_file():
                    try:
                        self.analysis_window.grab_release()
                        editor = PythonEditor(self.app, file_path, read_only=False)
                        editor.open_file_at_line(file_path, line_number)
                        editor.window.deiconify()
                        editor.window.attributes('-topmost', True)
                        editor.window.focus_force()
                        editor.window.after(100, lambda: editor.window.attributes('-topmost', False))
                    except Exception as e:
                        print(f"❗ Dosya açılamadı: {e}")
                menu.add_command(label=f"Kullanılmayan Metodu Aç: {file_name}", command=open_file)
                menu.tk_popup(event.x_root, event.y_root)
        
        tree.bind("<Button-3>", on_right_click)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=(0, 5))
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        if self.unused_methods:
            for method in self.unused_methods:
                tree.insert("", tk.END, values=(
                    method['name'],
                    os.path.basename(method['file']),
                    method['line'],
                    method['class'] or "Global"
                ))
        else:
            tree.insert("", tk.END, values=("Kullanılmayan metod bulunamadı", "", "", ""))

    def _create_all_methods_tab(self, parent):
        """Tüm metodlar sekmesi."""
        frame = ttk.Frame(parent)
        parent.add(frame, text="Tüm Metodlar")
        
        info_label = ttk.Label(frame, 
                              text="Çift tıklayarak metodun projedeki tüm geçişlerini görebilirsiniz",
                              font=("Arial", 9, "italic"))
        info_label.pack(pady=(5, 10))
        
        columns = ("Metod Adı", "Dosya", "Satır", "Sınıf", "Durumu")
        tree = ttk.Treeview(frame, columns=columns, show="headings")
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        def on_double_click(event):
            selection = tree.selection()
            if selection:
                item = selection[0]
                method_name = tree.item(item, "values")[0]
                if method_name and method_name != "Metod bulunamadı":
                    self.show_method_occurrences(method_name)
        
        tree.bind("<Double-1>", on_double_click)
        
        def on_right_click(event):
            iid = tree.identify_row(event.y)
            if iid:
                tree.selection_set(iid)
                values = tree.item(iid, "values")
                method_name = values[0]
                file_name = values[1]
                line_number = values[2]
                
                file_path = None
                for method in self.all_methods:
                    if (method['name'] == method_name and
                        os.path.basename(method['file']) == file_name and
                        str(method['line']) == str(line_number)):
                        file_path = method['file']
                        break
                if not file_path:
                    return

                menu = tk.Menu(tree, tearoff=0)
                def open_file():
                    try:
                        self.analysis_window.grab_release()
                        editor = PythonEditor(self.app, file_path, read_only=False)
                        editor.open_file_at_line(file_path, line_number)
                        editor.window.deiconify()
                        editor.window.attributes('-topmost', True)
                        editor.window.focus_force()
                        editor.window.after(100, lambda: editor.window.attributes('-topmost', False))
                    except Exception as e:
                        print(f"❗ Dosya açılamadı: {e}")
                menu.add_command(label=f"Metodu Aç: {file_name}", command=open_file)
                menu.tk_popup(event.x_root, event.y_root)
        
        tree.bind("<Button-3>", on_right_click)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=(0, 5))
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        unused_method_names = {m['name'] for m in self.unused_methods}
        duplicate_method_names = {name for name, methods in self.methods_by_name.items() if len(methods) > 1}
        
        if self.all_methods:
            for method in self.all_methods:
                status = []
                if method['name'] in unused_method_names:
                    status.append("Kullanılmıyor")
                if method['name'] in duplicate_method_names:
                    status.append("Duplikasyon")
                
                tree.insert("", tk.END, values=(
                    method['name'],
                    os.path.basename(method['file']),
                    method['line'],
                    method['class'] or "Global",
                    ", ".join(status) if status else "Normal"
                ))
        else:
            tree.insert("", tk.END, values=("Metod bulunamadı", "", "", "", ""))


if __name__ == "__main__":
    print("############################################################################################")
    print("   Bu dosya doğrudan çalıştırılamaz, Python Program Yöneticisi Metod Analiz modülüdür.")
    print("############################################################################################")
