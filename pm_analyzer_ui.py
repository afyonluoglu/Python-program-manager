# -*- coding: utf-8 -*-

import os
import tkinter as tk
from tkinter import ttk


class PythonAnalyzerUIMixin:
    """PythonAnalyzer için analiz sonuç penceresi ve sekmelerini oluşturan arayüz mixin sınıfı."""

    def _show_analysis_results(self, file_path, results):
        """Proje analiz sonuçlarını yeni bir pencerede gösterir."""
        # Yeni pencere oluştur
        analysis_window = tk.Toplevel(self.app)
        analysis_window.title(f"Proje Analizi - {os.path.basename(file_path)}")
        analysis_window.resizable(True, True)
        
        # Geometri yönetimini kullan
        self.app.load_or_center_window("python_analyzer", analysis_window, 900, 700)
          # Pencere kapatma işleyicisi
        def on_analysis_closing():
            geom = analysis_window.winfo_geometry()
            self.app.db.save_window_geometry("python_analyzer", geom)
            analysis_window.destroy()
        
        analysis_window.protocol("WM_DELETE_WINDOW", on_analysis_closing)
        # ESC tuşu ile pencereyi kapat
        analysis_window.bind("<Escape>", lambda e: on_analysis_closing())
        
        # Ana frame
        main_frame = ttk.Frame(analysis_window)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Notebook widget (sekmeler)
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Proje Özeti sekmesi
        self._create_project_summary_tab(notebook, results)
        
        # Dosyalar sekmesi
        self._create_files_tab(notebook, results)
        
        # İmport Analizi sekmesi
        self._create_project_imports_tab(notebook, results)
        
        # Proje İstatistikleri sekmesi
        self._create_project_stats_tab(notebook, results)
        
        # Yapısal Analiz sekmesi
        self._create_project_structure_tab(notebook, results)
        
        # Hatalar sekmesi (varsa)
        if results['errors']:
            self._create_project_errors_tab(notebook, results)

    def _create_project_summary_tab(self, notebook, results):
        """Proje özeti sekmesini oluşturur."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Proje Özeti")
        
        # Text widget ile bilgileri göster
        text_widget = tk.Text(frame, wrap=tk.WORD, padx=10, pady=10)
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Proje bilgilerini ekle
        main_file = os.path.basename(results['main_file'])
        project_dir = os.path.dirname(results['main_file'])
        
        content = f"""PROJE ÖZETİ
{'='*60}

Ana Dosya: {main_file}
Proje Dizini: {project_dir}
Toplam Dosya Sayısı: {results['file_count']}

GENEL İSTATİSTİKLER
{'='*60}

Toplam Satır       : {results['project_stats']['total_lines']:,}
Kod Satırları      : {results['project_stats']['code_lines']:,}
Yorum Satırları    : {results['project_stats']['comment_lines']:,}
Docstring Satırları: {results['project_stats']['docstring_lines']:,}
Boş Satırlar       : {results['project_stats']['blank_lines']:,}

Toplam Boyut       : {results['project_stats']['total_size']:,} byte ({results['project_stats']['total_size']/1024:.1f} KB)

YAPISAL BİLGİLER
{'='*60}

Toplam Fonksiyon   : {results['project_structure']['total_functions']}
Toplam Sınıf       : {results['project_structure']['total_classes']}

İMPORT İSTATİSTİKLERİ
{'='*60}

Standart Kütüphane : {len(results['project_imports']['builtin'])}
Üçüncü Taraf       : {len(results['project_imports']['third_party'])}
Kullanıcı Tanımlı  : {len(results['project_imports']['user_defined'])}

DOSYA LİSTESİ
{'='*60}

"""
        
        # Dosyaları klasörlere göre grupla
        base_dir = os.path.dirname(results['main_file'])
        folder_files = {}  # {folder: [(file_path, rel_path), ...]}
        
        for file_path in results['project_files']:
            rel_path = os.path.relpath(file_path, base_dir)
            folder = os.path.dirname(rel_path) if os.path.dirname(rel_path) else ''
            if folder not in folder_files:
                folder_files[folder] = []
            folder_files[folder].append((file_path, rel_path))
        
        # Klasörleri sırala (ana klasör önce, sonra alt klasörler alfabetik)
        sorted_folders = sorted(folder_files.keys(), key=lambda x: (x != '', x))
        
        file_index = 1
        for folder in sorted_folders:
            if folder:
                content += f"\n[{folder}]\n"
            
            toplam_satir = 0
            # Her klasör grubundaki dosyaları satır sayısına göre büyükten küçüğe sırala
            sorted_folder_files = sorted(
                folder_files[folder],
                key=lambda item: results['file_details'][item[0]]['code_stats']['total_lines'],
                reverse=True
            )
            for file_path, rel_path in sorted_folder_files:
                file_stats = results['file_details'][file_path]['code_stats']
                display_name = rel_path.replace('/', '\\')
                content += f"{file_index:2d}. {display_name} ({file_stats['total_lines']:,} satır)\n"
                toplam_satir += file_stats['total_lines']
                file_index += 1
        
            content += f"\n    Toplam Satır: {toplam_satir:,}\n"


        text_widget.insert(tk.END, content)
        text_widget.config(state=tk.DISABLED)

    def _create_files_tab(self, notebook, results):
        """Dosyalar sekmesini oluşturur."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Dosyalar")
        
        # TreeView ile dosyaları göster
        tree = ttk.Treeview(frame, columns=('lines', 'code', 'size'), show='tree headings')
        tree.heading('#0', text='Dosya Adı')
        tree.heading('lines', text='Toplam Satır')
        tree.heading('code', text='Kod Satırları')
        tree.heading('size', text='Boyut (KB)')
        
        # Kolon hizalama
        tree.column('lines', anchor='e')    # Toplam kolonunu sağa yasla
        tree.column('code', anchor='e')
        tree.column('size', anchor='e')

        # Sütun genişlikleri
        tree.column('#0', width=300)
        tree.column('lines', width=100)
        tree.column('code', width=100)
        tree.column('size', width=100)
        
        # Scrollbar ekle
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Dosyaları klasörlere göre grupla ve listele
        base_dir = os.path.dirname(results['main_file'])
        folder_files = {}  # {folder: [(file_path, rel_path), ...]}
        
        for file_path in results['project_files']:
            rel_path = os.path.relpath(file_path, base_dir)
            folder = os.path.dirname(rel_path) if os.path.dirname(rel_path) else ''
            if folder not in folder_files:
                folder_files[folder] = []
            folder_files[folder].append((file_path, rel_path))
        
        # Klasörleri sırala (ana klasör önce, sonra alt klasörler alfabetik)
        sorted_folders = sorted(folder_files.keys(), key=lambda x: (x != '', x))
        
        for folder in sorted_folders:
            for file_path, rel_path in folder_files[folder]:
                file_stats = results['file_details'][file_path]['code_stats']
                file_size = results['file_details'][file_path]['file_info']['size']
                
                # relative path'i Windows formatında göster
                display_name = rel_path.replace('/', '\\')
                
                # Ana dosya ise işaretle
                if file_path == results['main_file']:
                    display_name = f"★ {display_name} (ANA DOSYA)"
                
                tree.insert('', tk.END, 
                           text=display_name,
                           values=(
                               f"{file_stats['total_lines']:,}",
                               f"{file_stats['code_lines']:,}",
                               f"{file_size/1024:.1f}"
                           ))

    def _create_project_imports_tab(self, notebook, results):
        """Proje import analizi sekmesini oluşturur."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="İmportlar")
        
        # TreeView ile importları göster
        tree = ttk.Treeview(frame, columns=('module',), show='tree headings')
        tree.heading('#0', text='Kategori')
        tree.heading('module', text='Modül Adı')
        
        # Scrollbar ekle
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Builtin/Standart Kütüphane
        if results['project_imports']['builtin']:
            builtin_node = tree.insert('', tk.END, text=f"Standart Kütüphane ({len(results['project_imports']['builtin'])})", open=True)
            for module in results['project_imports']['builtin']:
                tree.insert(builtin_node, tk.END, text='', values=(module,))
        
        # Third-party
        if results['project_imports']['third_party']:
            third_party_node = tree.insert('', tk.END, text=f"Üçüncü Taraf Kütüphaneler ({len(results['project_imports']['third_party'])})", open=True)
            for module in results['project_imports']['third_party']:
                tree.insert(third_party_node, tk.END, text='', values=(module,))
        
        # User-defined
        if results['project_imports']['user_defined']:
            user_node = tree.insert('', tk.END, text=f"Kullanıcı Tanımlı Modüller ({len(results['project_imports']['user_defined'])})", open=True)
            for module in results['project_imports']['user_defined']:
                tree.insert(user_node, tk.END, text='', values=(module,))

    def _create_project_stats_tab(self, notebook, results):
        """Proje kod istatistikleri sekmesini oluşturur."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="İstatistikler")
        
        # Frame içinde istatistikleri göster
        stats_frame = ttk.LabelFrame(frame, text="Proje Satır İstatistikleri")
        stats_frame.pack(fill=tk.X, padx=10, pady=5)
        
        stats = results['project_stats']
        total = stats['total_lines']
        
        if total > 0:
            # İstatistik satırları
            ttk.Label(stats_frame, text=f"Toplam Satır: {total:,}").pack(anchor=tk.W, padx=10, pady=2)
            ttk.Label(stats_frame, text=f"Kod Satırları: {stats['code_lines']:,} ({stats['code_lines']/total*100:.1f}%)").pack(anchor=tk.W, padx=10, pady=2)
            ttk.Label(stats_frame, text=f"Yorum Satırları: {stats['comment_lines']:,} ({stats['comment_lines']/total*100:.1f}%)").pack(anchor=tk.W, padx=10, pady=2)
            ttk.Label(stats_frame, text=f"Docstring Satırları: {stats['docstring_lines']:,} ({stats['docstring_lines']/total*100:.1f}%)").pack(anchor=tk.W, padx=10, pady=2)
            ttk.Label(stats_frame, text=f"Boş Satırlar: {stats['blank_lines']:,} ({stats['blank_lines']/total*100:.1f}%)").pack(anchor=tk.W, padx=10, pady=2)
        
        # Proje özet bilgiler
        summary_frame = ttk.LabelFrame(frame, text="Proje Özeti")
        summary_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(summary_frame, text=f"Toplam Dosya: {results['file_count']}").pack(anchor=tk.W, padx=10, pady=2)
        ttk.Label(summary_frame, text=f"Toplam Boyut: {stats['total_size']:,} byte ({stats['total_size']/1024:.1f} KB)").pack(anchor=tk.W, padx=10, pady=2)
        ttk.Label(summary_frame, text=f"Toplam Fonksiyon: {results['project_structure']['total_functions']}").pack(anchor=tk.W, padx=10, pady=2)
        ttk.Label(summary_frame, text=f"Toplam Sınıf: {results['project_structure']['total_classes']}").pack(anchor=tk.W, padx=10, pady=2)
        
        total_imports = len(results['project_imports']['builtin']) + len(results['project_imports']['third_party']) + len(results['project_imports']['user_defined'])
        ttk.Label(summary_frame, text=f"Toplam İmport: {total_imports}").pack(anchor=tk.W, padx=10, pady=2)

        # Dosya bazlı detaylar
        details_frame = ttk.LabelFrame(frame, text="Dosya Detayları")
        details_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # TreeView ile dosya detayları
        detail_tree = ttk.Treeview(details_frame, columns=('total', 'code', 'comment', 'blank'), show='tree headings')
        detail_tree.heading('#0', text='Dosya')
        detail_tree.heading('total', text='Toplam')
        detail_tree.heading('code', text='Kod')
        detail_tree.heading('comment', text='Yorum')
        detail_tree.heading('blank', text='Boş')
        
        # Kolon hizalama
        detail_tree.column('total', anchor='e')    # Toplam kolonunu sağa yasla
        detail_tree.column('code', anchor='e')
        detail_tree.column('comment', anchor='e')
        detail_tree.column('blank', anchor='e')

        detail_scrollbar = ttk.Scrollbar(details_frame, orient=tk.VERTICAL, command=detail_tree.yview)
        detail_tree.configure(yscrollcommand=detail_scrollbar.set)
        
        detail_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        detail_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        for file_path in results['project_files']:
            file_name = os.path.basename(file_path)
            file_stats = results['file_details'][file_path]['code_stats']
            
            detail_tree.insert('', tk.END,
                             text=file_name,
                             values=(
                                f"{file_stats['total_lines']:,}",    # Bindelik ayıraçlı
                                f"{file_stats['code_lines']:,}",
                                f"{file_stats['comment_lines']:,}",
                                f"{file_stats['blank_lines']:,}"                                 
                             ))

    def _create_project_structure_tab(self, notebook, results):
        """Proje yapısal analiz sekmesini oluşturur."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Yapısal Analiz")
        
        # TreeView ile yapısal elementleri göster
        tree = ttk.Treeview(frame, columns=('file', 'line', 'info'), show='tree headings')
        tree.heading('#0', text='Ad')
        tree.heading('file', text='Dosya')
        tree.heading('line', text='Satır')
        tree.heading('info', text='Detay')
        
        # Sütun genişlikleri
        tree.column('#0', width=200)
        tree.column('file', width=150)
        tree.column('line', width=80)
        tree.column('info', width=200)
        
        # Kolon hizalama
        tree.column('line', anchor='e')    # Satır kolonunu sağa yasla

        # Scrollbar ekle
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Sınıfları ekle
        if results['project_structure']['classes']:
            classes_node = tree.insert('', tk.END, text=f"Sınıflar ({len(results['project_structure']['classes'])})", open=True)
            for cls in sorted(results['project_structure']['classes'], key=lambda x: (x['file'], x['line'])):
                cls_info = f"{len(cls['methods'])} method"
                if cls['bases']:
                    cls_info += f", inherit: {', '.join(cls['bases'])}"
                cls_node = tree.insert(classes_node, tk.END, 
                                     text=cls['name'], 
                                     values=(cls['file'], cls['line'], "    " + cls_info))
                
                # Sınıfın methodlarını ekle
                for method in sorted(cls['methods'], key=lambda x: x['line']):
                    tree.insert(cls_node, tk.END, 
                              text=method['name'], 
                              values=('', method['line'], f"{method['args']} parametre"))
        
        # Bağımsız fonksiyonları ekle
        standalone_functions = [f for f in results['project_structure']['functions'] if not f.get('is_method', False)]
        if standalone_functions:
            funcs_node = tree.insert('', tk.END, text=f"Fonksiyonlar ({len(standalone_functions)})", open=True)
            for func in sorted(standalone_functions, key=lambda x: (x['file'], x['line'])):
                tree.insert(funcs_node, tk.END, 
                          text=func['name'], 
                          values=(func['file'], func['line'], f"{func['args']} parametre"))

    def _create_project_errors_tab(self, notebook, results):
        """Proje hataları sekmesini oluşturur."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Hatalar")
        
        # Text widget ile hataları göster
        text_widget = tk.Text(frame, wrap=tk.WORD, padx=10, pady=10)
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Hataları ekle
        for i, error in enumerate(results['errors'], 1):
            text_widget.insert(tk.END, f"{i}. {error}\n\n")
        
        text_widget.config(state=tk.DISABLED)
