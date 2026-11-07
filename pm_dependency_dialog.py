# -*- coding: utf-8 -*-

import os
import tkinter as tk
from tkinter import ttk, messagebox


class DependencyAnalysisDialog:
    """Python dosyası için dependency analizi yapıp sonuçları 4 sekmeli bir pencerede gösteren sınıf."""

    def __init__(self, app, file_path):
        self.app = app
        self.file_path = file_path
        self._start_analysis()

    def _start_analysis(self):
        file_path = self.file_path
        try:
            # Proje dosyalarını keşfet
            project_files = self.app.python_analyzer._discover_project_files(file_path)
            
            # Dependency analizi yap
            dependency_results = self.app.dependency_analyzer.analyze_project_dependencies(project_files)
            
            # Analiz penceresini göster
            self._show_dependency_analysis_results(file_path, dependency_results, project_files)
            
            # History'ye kaydet
            self.app.db.add_history(f"Dependency Analizi: {file_path}", "method_analysis")            
        except Exception as e:
            messagebox.showerror("Dependency Analizi Hatası", 
                               f"Dependency analizi yapılırken hata oluştu:\n{e}", 
                               parent=self.app)

    def _show_dependency_analysis_results(self, file_path, results, project_files):
        """Dependency analizi sonuçlarını 4 sekmeli bir pencerede gösterir."""
        # Analiz penceresi oluştur
        analysis_window = tk.Toplevel(self.app)
        analysis_window.title(f"Dependency Analizi - {os.path.basename(file_path)}")
        analysis_window.resizable(True, True)
        
        # Geometri yönetimini kullan
        self.app.load_or_center_window("dependency_analyzer", analysis_window, 800, 600)
        
        # Pencere kapatma işleyicisi
        def on_dependency_closing():
            geom = analysis_window.winfo_geometry()
            self.app.db.save_window_geometry("dependency_analyzer", geom)
            analysis_window.destroy()
        
        analysis_window.protocol("WM_DELETE_WINDOW", on_dependency_closing)
        # ESC tuşu ile pencereyi kapat
        analysis_window.bind("<Escape>", lambda e: on_dependency_closing())
        
        # Ana notebook widget
        notebook = ttk.Notebook(analysis_window)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 1. Özet Sekmesi
        summary_frame = ttk.Frame(notebook)
        notebook.add(summary_frame, text="📊 Özet")
        self._create_summary_tab(summary_frame, results, project_files)
        
        # 2. Yüklü Paketler Sekmesi
        installed_frame = ttk.Frame(notebook)
        notebook.add(installed_frame, text="✅ Yüklü Paketler")
        self._create_installed_packages_tab(installed_frame, results)
        
        # 3. Eksik Paketler Sekmesi
        missing_frame = ttk.Frame(notebook)
        notebook.add(missing_frame, text="❌ Eksik Paketler")
        self._create_missing_packages_tab(missing_frame, results)
        
        # 4. Requirements.txt Sekmesi
        requirements_frame = ttk.Frame(notebook)
        notebook.add(requirements_frame, text="📄 Requirements.txt")
        self._create_requirements_tab(requirements_frame, results, os.path.dirname(file_path))
        
        # Modal pencere davranışı
        analysis_window.transient(self.app)
        analysis_window.grab_set()
        analysis_window.focus_set()

    def _create_summary_tab(self, parent, results, project_files):
        """Özet sekmesini oluşturur."""
        # Ana frame
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Başlık
        title_label = ttk.Label(main_frame, text="Dependency Analizi Özeti", 
                               font=("Arial", 14, "bold"))
        title_label.pack(pady=(0, 15))
        
        # İstatistikler frame
        stats_frame = ttk.LabelFrame(main_frame, text="İstatistikler", padding=10)
        stats_frame.pack(fill="x", pady=(0, 15))
        
        # İstatistik bilgileri
        stats_info = [
            ("Analiz Edilen Dosya Sayısı", len(project_files)),
            ("Toplam Import Sayısı", len(results['all_imports'])),
            ("Builtin Modül Sayısı", len(results['builtin_modules'])),
            ("Stdlib Modül Sayısı", len(results['stdlib_modules'])),
            ("Yüklü Paket Sayısı", len(results['installed_packages'])),
            ("Eksik Paket Sayısı", len(results['missing_packages']))
        ]
        
        for i, (label, value) in enumerate(stats_info):
            row_frame = ttk.Frame(stats_frame)
            row_frame.pack(fill="x", pady=2)
            
            ttk.Label(row_frame, text=f"{label}:", width=25, anchor="w").pack(side="left")
            ttk.Label(row_frame, text=str(value), font=("Arial", 10, "bold")).pack(side="left")
        
        # Proje dosyaları frame
        files_frame = ttk.LabelFrame(main_frame, text="Analiz Edilen Dosyalar", padding=10)
        files_frame.pack(fill="both", expand=True)
        
        # Dosya listesi
        files_listbox = tk.Listbox(files_frame, font=("Consolas", 9))
        files_scrollbar = ttk.Scrollbar(files_frame, orient="vertical", command=files_listbox.yview)
        files_listbox.configure(yscrollcommand=files_scrollbar.set)
        
        files_listbox.pack(side="left", fill="both", expand=True)
        files_scrollbar.pack(side="right", fill="y")
        
        for file_path in project_files:
            files_listbox.insert(tk.END, file_path)

    def _create_installed_packages_tab(self, parent, results):
        """Yüklü paketler sekmesini oluşturur."""
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Başlık
        title_label = ttk.Label(main_frame, text="Yüklü Paketler", 
                               font=("Arial", 14, "bold"))
        title_label.pack(pady=(0, 15))
        
        # Treeview for installed packages
        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill="both", expand=True)
        
        columns = ("Package", "Type")
        tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        
        tree.heading("Package", text="Paket Adı")
        tree.heading("Type", text="Tür")
        
        tree.column("Package", width=400)
        tree.column("Type", width=150)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Builtin modules
        for module in results['builtin_modules']:
            tree.insert("", tk.END, values=(module, "Builtin"))
        
        # Stdlib modules
        for module in results['stdlib_modules']:
            tree.insert("", tk.END, values=(module, "Stdlib"))
            
        # Installed packages
        for package in results['installed_packages']:
            tree.insert("", tk.END, values=(package, "3rd Party"))

    def _create_missing_packages_tab(self, parent, results):
        """Eksik paketler sekmesini oluşturur."""
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Başlık
        title_label = ttk.Label(main_frame, text="Eksik Paketler", 
                               font=("Arial", 14, "bold"))
        title_label.pack(pady=(0, 15))
        
        if not results['missing_packages']:
            # Eksik paket yoksa
            no_missing_label = ttk.Label(main_frame, 
                                        text="🎉 Tebrikler! Tüm gerekli paketler yüklü.", 
                                        font=("Arial", 12), foreground="darkblue")
            no_missing_label.pack(pady=50)
        else:
            # Eksik paketler listesi
            listbox_frame = ttk.LabelFrame(main_frame, text="Eksik Paketler", padding=10)
            listbox_frame.pack(fill="both", expand=True, pady=(0, 15))
            
            listbox = tk.Listbox(listbox_frame, font=("Consolas", 10))
            listbox_scrollbar = ttk.Scrollbar(listbox_frame, orient="vertical", command=listbox.yview)
            listbox.configure(yscrollcommand=listbox_scrollbar.set)
            
            listbox.pack(side="left", fill="both", expand=True)
            listbox_scrollbar.pack(side="right", fill="y")
            
            for package in results['missing_packages']:
                listbox.insert(tk.END, package)
            
            # Pip install komutu
            if results['pip_install_command']:
                cmd_frame = ttk.LabelFrame(main_frame, text="Kurulum Komutu", padding=10)
                cmd_frame.pack(fill="x")
                
                cmd_text = tk.Text(cmd_frame, height=3, font=("Consolas", 10))
                cmd_text.pack(fill="x")
                cmd_text.insert("1.0", results['pip_install_command'])
                cmd_text.configure(state="disabled")
                
                # Kopyala butonu
                copy_button = ttk.Button(cmd_frame, text="📋 Komutu Kopyala",
                                       command=lambda: self._copy_to_clipboard(results['pip_install_command']))
                copy_button.pack(pady=(10, 0))

    def _create_requirements_tab(self, parent, results, project_dir):
        """Requirements.txt sekmesini oluşturur."""
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Başlık
        title_label = ttk.Label(main_frame, text="Requirements.txt", 
                               font=("Arial", 14, "bold"))
        title_label.pack(pady=(0, 15))
        
        # Requirements içeriği
        content_frame = ttk.LabelFrame(main_frame, text="Requirements.txt İçeriği", padding=10)
        content_frame.pack(fill="both", expand=True, pady=(0, 15))
        
        text_widget = tk.Text(content_frame, font=("Consolas", 10))
        text_scrollbar = ttk.Scrollbar(content_frame, orient="vertical", command=text_widget.yview)
        text_widget.configure(yscrollcommand=text_scrollbar.set)
        
        text_widget.pack(side="left", fill="both", expand=True)
        text_scrollbar.pack(side="right", fill="y")
        
        # Requirements içeriğini ekle
        requirements_content = "\n".join(results['requirements'])
        text_widget.insert("1.0", requirements_content)
        text_widget.configure(state="disabled")
        
        # Butonlar frame
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill="x")
        
        # Kopyala butonu
        copy_button = ttk.Button(buttons_frame, text="📋 İçeriği Kopyala",
                               command=lambda: self._copy_to_clipboard(requirements_content))
        copy_button.pack(side="left", padx=(0, 10))
        
        # Kaydet butonu
        save_button = ttk.Button(buttons_frame, text="💾 Requirements.txt Kaydet",
                               command=lambda: self._save_requirements_file(project_dir, results['requirements']))
        save_button.pack(side="left")

    def _copy_to_clipboard(self, text):
        """Metni panoya kopyalar."""
        try:
            self.app.clipboard_clear()
            self.app.clipboard_append(text)
            messagebox.showinfo("Başarılı", "Metin panoya kopyalandı!", parent=self.app)
        except Exception as e:
            messagebox.showerror("Hata", f"Panoya kopyalarken hata: {e}", parent=self.app)

    def _save_requirements_file(self, project_dir, requirements):
        """Requirements.txt dosyasını kaydeder."""
        try:
            req_file_path = self.app.dependency_analyzer.generate_requirements_file(project_dir, requirements)
            messagebox.showinfo("Başarılı", 
                              f"Requirements.txt dosyası kaydedildi:\n{req_file_path}", 
                              parent=self.app)
        except Exception as e:
            messagebox.showerror("Hata", 
                               f"Requirements.txt kaydedilirken hata:\n{e}", 
                               parent=self.app)

