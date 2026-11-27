# -*- coding: utf-8 -*-

import os
import ast
import sys
from tkinter import messagebox
from datetime import datetime

from pm_dependency_analyzer import DependencyAnalyzer, METADATA_AVAILABLE
from pm_analyzer_ui import PythonAnalyzerUIMixin


class PythonAnalyzer(PythonAnalyzerUIMixin):
    """Python dosyalarını analiz etmek için sınıf."""
    
    def __init__(self, app_instance):
        self.app = app_instance    
        
    def analyze_python_file(self, file_path):
        """Python dosyasını ve bağımlı kullanıcı dosyalarını analiz eder ve sonuçları bir pencerede gösterir."""
        try:
            print(f"[DEBUG] Python Proje Analizi başlatıldı: {file_path}")
            
            if not os.path.exists(file_path):
                messagebox.showerror("Hata", f"Dosya bulunamadı: {file_path}", parent=self.app)
                return
            
            if not file_path.lower().endswith('.py'):
                messagebox.showerror("Hata", "Sadece Python dosyaları (.py) analiz edilebilir.", parent=self.app)
                return
            
            # Tüm bağımlı dosyaları bul
            print(f"[DEBUG] Bağımlı dosyalar keşfediliyor...")
            all_project_files = self._discover_project_files(file_path)
            print(f"[DEBUG] Bulunan dosya sayısı: {len(all_project_files)}")
            
            # Dosyaları analiz et
            print(f"[DEBUG] Proje analizi yapılıyor...")
            analysis_results = self._perform_project_analysis(file_path, all_project_files)
            print(f"[DEBUG] Analiz tamamlandı. Toplam satır: {analysis_results['project_stats']['total_lines']}")
            
            # Sonuçları göster
            print(f"[DEBUG] Sonuçlar penceresi açılıyor...")
            self._show_analysis_results(file_path, analysis_results)
            print(f"[DEBUG] Python Proje Analizi başarıyla tamamlandı!")

            # History'ye kaydet
            self.app.db.add_history(f"Python Dosya Analizi: {file_path}", "method_analysis")            

            
        except Exception as e:
            messagebox.showerror("Analiz Hatası", f"Dosya analizi sırasında bir hata oluştu:\n{e}", parent=self.app)    
    def _analyze_ast(self, tree, results, base_dir=None):
        """AST kullanarak kod yapısını analiz eder."""
        for node in ast.walk(tree):
            # Import analizleri
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self._categorize_import(alias.name, results, base_dir=base_dir)
            elif isinstance(node, ast.ImportFrom):
                if getattr(node, 'level', 0) > 0:
                    rel_label = '.' * node.level + (node.module or '')
                    if rel_label and rel_label not in results['imports']['user_defined']:
                        results['imports']['user_defined'].append(rel_label)
                elif node.module:
                    self._categorize_import(node.module, results, base_dir=base_dir)
            
            # Fonksiyon tanımları
            elif isinstance(node, ast.FunctionDef):
                func_info = {
                    'name': node.name,
                    'line': node.lineno,
                    'args': len(node.args.args),
                    'is_method': False
                }
                # Eğer bir sınıf içindeyse method olarak işaretle
                for parent in ast.walk(tree):
                    if isinstance(parent, ast.ClassDef):
                        for child in ast.walk(parent):
                            if child is node:
                                func_info['is_method'] = True
                                break
                
                results['functions'].append(func_info)
            
            # Sınıf tanımları
            elif isinstance(node, ast.ClassDef):
                class_info = {
                    'name': node.name,
                    'line': node.lineno,
                    'methods': [],
                    'bases': [base.id if isinstance(base, ast.Name) else str(base) for base in node.bases]
                }
                
                # Sınıf içindeki methodları bul
                for item in node.body:
                    if isinstance(item, ast.FunctionDef):
                        class_info['methods'].append({
                            'name': item.name,
                            'line': item.lineno,
                            'args': len(item.args.args)
                        })
                
                results['classes'].append(class_info)

    def _categorize_import(self, module_name, results, base_dir=None):
        """Import'u kategorize eder (builtin, third-party, user-defined)."""
        # Python builtin modülleri
        builtin_modules = set(sys.builtin_module_names)
        
        # Standart kütüphane modülleri
        stdlib_modules = {
            'os', 'sys', 'datetime', 'json', 'csv', 'sqlite3', 'tkinter', 'threading',
            'subprocess', 'shutil', 'pathlib', 're', 'math', 'random', 'collections',
            'itertools', 'functools', 'operator', 'time', 'urllib', 'http', 'email',
            'html', 'xml', 'zipfile', 'tarfile', 'gzip', 'pickle', 'hashlib', 'hmac',
            'base64', 'uuid', 'logging', 'unittest', 'doctest', 'argparse', 'configparser',
            'io', 'tempfile', 'glob', 'fnmatch', 'platform', 'socket', 'ssl', 'ftplib',
            'smtplib', 'imaplib', 'poplib', 'telnetlib', 'webbrowser'
        } | set(getattr(sys, 'stdlib_module_names', set()))
        
        # Ana modül adını al (noktadan önceki kısım)
        main_module = module_name.split('.')[0]
        
        if main_module in builtin_modules or main_module in stdlib_modules:
            if module_name not in results['imports']['builtin']:
                results['imports']['builtin'].append(module_name)
        else:
            # Kullanıcı tanımlı mı yoksa third-party mı kontrol et
            try:
                current_dir = os.path.dirname(results['file_info']['path'])
                search_dirs = [current_dir]
                if base_dir and os.path.abspath(base_dir) != os.path.abspath(current_dir):
                    search_dirs.append(base_dir)
                module_parts = [part for part in module_name.split('.') if part]

                is_user_defined = False
                for directory in search_dirs:
                    if not directory:
                        continue
                    potential_file = os.path.join(directory, main_module + '.py')
                    potential_pkg_dir = os.path.join(directory, main_module)
                    potential_sub_file = os.path.join(directory, *module_parts) + '.py' if module_parts else ''
                    potential_sub_init = os.path.join(directory, *module_parts, '__init__.py') if module_parts else ''

                    if (os.path.isfile(potential_file) or os.path.isdir(potential_pkg_dir) or
                            (potential_sub_file and os.path.isfile(potential_sub_file)) or
                            (potential_sub_init and os.path.isfile(potential_sub_init))):
                        is_user_defined = True
                        break

                if is_user_defined:
                    if module_name not in results['imports']['user_defined']:
                        results['imports']['user_defined'].append(module_name)
                else:
                    # Third-party olarak kategorize et
                    if module_name not in results['imports']['third_party']:
                        results['imports']['third_party'].append(module_name)
            except Exception:
                # Hata durumunda third-party olarak kategorize et
                if module_name not in results['imports']['third_party']:
                    results['imports']['third_party'].append(module_name)

    def _discover_project_files(self, main_file_path):
        """Ana dosyadan başlayarak tüm kullanıcı tanımlı import dosyalarını keşfeder."""
        discovered_files = set()
        to_process = [main_file_path]
        processed_keys = set()
        
        base_dir = os.path.dirname(os.path.abspath(main_file_path))
        
        while to_process:
            current_file = to_process.pop(0)
            norm_key = os.path.normcase(os.path.abspath(current_file))
            if norm_key in processed_keys:
                continue
                
            processed_keys.add(norm_key)
            discovered_files.add(current_file)
            
            # Dosyadaki importları analiz et
            user_imports = self._get_user_defined_imports(current_file, base_dir)
            
            for import_file in user_imports:
                import_key = os.path.normcase(os.path.abspath(import_file))
                if import_key not in processed_keys and os.path.isfile(import_file):
                    to_process.append(import_file)
        
        return sorted(discovered_files)

    def _get_user_defined_imports(self, file_path, base_dir):
        """Dosyadaki kullanıcı tanımlı importları bulur (paketler ve göreli importlar dahil)."""
        user_imports = []
        seen_keys = set()
        abs_base = os.path.abspath(base_dir)

        def add_candidate(path):
            if path and os.path.isfile(path):
                key = os.path.normcase(os.path.abspath(path))
                if key not in seen_keys:
                    seen_keys.add(key)
                    user_imports.append(path)

        def add_non_empty_parent_inits(parts, search_root):
            """Ara paketlerdeki boş olmayan __init__.py dosyalarını da keşfe ekler."""
            for depth in range(1, len(parts)):
                init_path = os.path.join(search_root, *parts[:depth], '__init__.py')
                try:
                    abs_init = os.path.abspath(init_path)
                    if (os.path.isfile(abs_init) and
                            os.path.commonpath([abs_init, abs_base]) == abs_base and
                            os.path.getsize(abs_init) > 0):
                        with open(abs_init, 'r', encoding='utf-8-sig', errors='ignore') as init_f:
                            if init_f.read().strip():
                                add_candidate(abs_init)
                except Exception:
                    continue

        content = None
        for encoding in ('utf-8-sig', 'latin1', 'cp1252', 'iso-8859-1'):
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    content = f.read()
                break
            except (UnicodeDecodeError, FileNotFoundError):
                if not os.path.exists(file_path):
                    return user_imports
                continue
            except Exception:
                return user_imports

        if content is None:
            return user_imports

        try:
            tree = ast.parse(content, filename=file_path)
            current_dir = os.path.dirname(os.path.abspath(file_path))

            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        parts = [p for p in alias.name.split('.') if p]
                        import_file = self._resolve_import_path(alias.name, base_dir)
                        if import_file:
                            add_non_empty_parent_inits(parts, abs_base)
                            add_candidate(import_file)

                elif isinstance(node, ast.ImportFrom):
                    if node.level and node.level > 0:
                        search_root = current_dir
                        for _ in range(node.level - 1):
                            search_root = os.path.dirname(search_root)
                    else:
                        search_root = abs_base

                    mod_parts = [p for p in node.module.split('.') if p] if node.module else []
                    has_non_submodule_alias = False

                    for alias in node.names:
                        if alias.name == '*':
                            has_non_submodule_alias = True
                            continue
                        sub_parts = mod_parts + [alias.name]
                        sub_file = self._resolve_import_path('.'.join(sub_parts), base_dir, search_root=search_root)
                        if sub_file:
                            add_non_empty_parent_inits(sub_parts, search_root)
                            add_candidate(sub_file)
                        else:
                            has_non_submodule_alias = True

                    if has_non_submodule_alias and mod_parts:
                        mod_file = self._resolve_import_path('.'.join(mod_parts), base_dir, search_root=search_root)
                        if mod_file:
                            add_non_empty_parent_inits(mod_parts, search_root)
                            add_candidate(mod_file)

        except SyntaxError:
            pass  # Syntax hatası varsa bu dosyayı atla
        except Exception:
            pass  # Diğer hatalar için de atla

        return user_imports

    def _resolve_import_path(self, module_name, base_dir, search_root=None):
        """Import adını dosya yoluna çevirir; önce en spesifik paket/modül yolunu arar."""
        if not module_name:
            return None

        module_parts = [part for part in module_name.split('.') if part]
        if not module_parts:
            return None

        abs_base = os.path.abspath(base_dir)
        abs_search_root = os.path.abspath(search_root) if search_root else abs_base
        is_relative_root = os.path.normcase(abs_search_root) != os.path.normcase(abs_base)

        # Mutlak importlarda builtin, stdlib ve bilinen 3. parti paketleri ele
        if not is_relative_root:
            builtin_modules = set(sys.builtin_module_names)
            stdlib_modules = {
                'os', 'sys', 'datetime', 'json', 'csv', 'sqlite3', 'tkinter', 'threading',
                'subprocess', 'shutil', 'pathlib', 're', 'math', 'random', 'collections',
                'itertools', 'functools', 'operator', 'time', 'urllib', 'http', 'email',
                'html', 'xml', 'zipfile', 'tarfile', 'gzip', 'pickle', 'hashlib', 'hmac',
                'base64', 'uuid', 'logging', 'unittest', 'doctest', 'argparse', 'configparser',
                'io', 'tempfile', 'glob', 'fnmatch', 'platform', 'socket', 'ssl', 'ftplib',
                'smtplib', 'imaplib', 'poplib', 'telnetlib', 'webbrowser', 'ast', 'inspect',
                'typing', 'dataclasses', 'abc', 'copy', 'enum', 'traceback', 'warnings',
                'contextlib', 'decimal', 'fractions', 'statistics', 'struct', 'codecs',
                'textwrap', 'difflib', 'pprint', 'reprlib', 'heapq', 'bisect', 'array',
                'weakref', 'types', 'gc', 'dis', 'atexit', 'queue', 'asyncio', 'concurrent',
                'multiprocessing', 'signal', 'mmap', 'ctypes',
                # Yaygın üçüncü taraf kütüphaneler (site-packages)
                'customtkinter', 'tkcalendar', 'PIL', 'pillow', 'numpy', 'pandas',
                'matplotlib', 'pygame', 'requests', 'bs4', 'beautifulsoup4',
                'flask', 'django', 'scipy', 'cv2', 'opencv', 'sklearn', 'scikit',
                'tensorflow', 'torch', 'keras', 'pytest', 'setuptools', 'pip',
                'wheel', 'pyinstaller', 'cx_Freeze', 'PyQt5', 'PyQt6', 'PySide2', 'PySide6'
            } | set(getattr(sys, 'stdlib_module_names', set()))

            main_module = module_parts[0]
            if main_module in builtin_modules or main_module in stdlib_modules:
                return None

        def is_within_project(path):
            """Dosyanın proje dizini içinde olup olmadığını kontrol eder."""
            try:
                abs_path = os.path.abspath(path)
                if 'site-packages' in abs_path.lower() or 'dist-packages' in abs_path.lower():
                    return False
                return os.path.commonpath([abs_path, abs_base]) == abs_base
            except Exception:
                return False

        # 1. En spesifik doğrudan yollar: <root>/a/b/c.py ve <root>/a/b/c/__init__.py
        direct_candidates = [
            os.path.join(abs_search_root, *module_parts) + '.py',
            os.path.join(abs_search_root, *module_parts, '__init__.py'),
        ]
        for candidate in direct_candidates:
            if os.path.isfile(candidate) and is_within_project(candidate):
                return os.path.abspath(candidate)

        # Göreli importlarda yalnızca hesaplanan arama kökü geçerlidir
        if is_relative_root:
            return None

        # 2. Yedek özyinelemeli arama (ör. sys.path'e eklenen alt dizinler için)
        excluded_dirs = {'__pycache__', '.git', '.vscode', 'venv', '.venv', 'env', '__pypackages__'}
        for root, dirs, _ in os.walk(abs_base):
            dirs[:] = [d for d in dirs if d not in excluded_dirs]
            candidate_py = os.path.join(root, *module_parts) + '.py'
            if os.path.isfile(candidate_py) and is_within_project(candidate_py):
                return os.path.abspath(candidate_py)

            candidate_init = os.path.join(root, *module_parts, '__init__.py')
            if os.path.isfile(candidate_init) and is_within_project(candidate_init):
                return os.path.abspath(candidate_init)

        return None

    def _perform_project_analysis(self, main_file_path, all_files):
        """Proje dosyalarının toplu analizini yapar."""
        base_dir = os.path.dirname(main_file_path)
        results = {
            'main_file': main_file_path,
            'base_dir': base_dir,
            'project_files': all_files,
            'file_count': len(all_files),
            'file_details': {},
            'project_stats': {
                'total_lines': 0,
                'code_lines': 0,
                'comment_lines': 0,
                'blank_lines': 0,
                'docstring_lines': 0,
                'total_size': 0
            },
            'project_imports': {
                'builtin': set(),
                'third_party': set(),
                'user_defined': set()
            },
            'project_structure': {
                'total_functions': 0,
                'total_classes': 0,
                'functions': [],
                'classes': []
            },
            'errors': []
        }
        
        # Her dosyayı ayrı ayrı analiz et
        for file_path in all_files:
            try:
                file_analysis = self._perform_single_file_analysis(file_path, base_dir=base_dir)
                
                # Dosya detaylarını kaydet
                results['file_details'][file_path] = file_analysis
                
                # Proje istatistiklerini güncelle
                stats = file_analysis['code_stats']
                results['project_stats']['total_lines'] += stats['total_lines']
                results['project_stats']['code_lines'] += stats['code_lines']
                results['project_stats']['comment_lines'] += stats['comment_lines']
                results['project_stats']['blank_lines'] += stats['blank_lines']
                results['project_stats']['docstring_lines'] += stats['docstring_lines']
                results['project_stats']['total_size'] += file_analysis['file_info']['size']
                
                # Import bilgilerini birleştir
                for category in ['builtin', 'third_party', 'user_defined']:
                    results['project_imports'][category].update(file_analysis['imports'][category])
                
                # Yapısal elementleri birleştir
                results['project_structure']['total_functions'] += len(file_analysis['functions'])
                results['project_structure']['total_classes'] += len(file_analysis['classes'])
                
                # Fonksiyon ve sınıf bilgilerini dosya adıyla birlikte kaydet
                # Relative path kullanarak alt klasör bilgisini de göster
                rel_path = os.path.relpath(file_path, base_dir)
                for func in file_analysis['functions']:
                    func_copy = func.copy()
                    func_copy['file'] = rel_path
                    func_copy['full_path'] = file_path
                    results['project_structure']['functions'].append(func_copy)
                
                for cls in file_analysis['classes']:
                    cls_copy = cls.copy()
                    cls_copy['file'] = rel_path
                    cls_copy['full_path'] = file_path
                    results['project_structure']['classes'].append(cls_copy)
                
                # Hataları topla
                if file_analysis['errors']:
                    results['errors'].extend([f"{os.path.basename(file_path)}: {error}" for error in file_analysis['errors']])
                    
            except Exception as e:
                results['errors'].append(f"{os.path.basename(file_path)}: Analiz hatası - {e}")
        
        # Set'leri listeye çevir
        for category in ['builtin', 'third_party', 'user_defined']:
            results['project_imports'][category] = sorted(list(results['project_imports'][category]))
        
        return results

    def _perform_single_file_analysis(self, file_path, base_dir=None):
        """Tek dosyanın detaylı analizini yapar (eski _perform_analysis fonksiyonu)."""
        results = {
            'file_info': {},
            'imports': {
                'builtin': [],
                'third_party': [],
                'user_defined': []
            },
            'code_stats': {
                'total_lines': 0,
                'code_lines': 0,
                'comment_lines': 0,
                'blank_lines': 0,
                'docstring_lines': 0
            },
            'functions': [],
            'classes': [],
            'errors': []
        }

        # Dosya bilgileri
        file_stat = os.stat(file_path)
        results['file_info'] = {
            'name': os.path.basename(file_path),
            'size': file_stat.st_size,
            'modified': datetime.fromtimestamp(file_stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
            'path': file_path
        }

        try:
            # Dosyayı oku - utf-8-sig: BOM karakterini otomatik olarak kaldırır
            with open(file_path, 'r', encoding='utf-8-sig') as f:
                content = f.read()
            
            # Satır bazlı analiz
            lines = content.split('\n')
            results['code_stats']['total_lines'] = len(lines)
            
            in_multiline_string = False
            string_delimiter = None
            
            for line in lines:
                stripped = line.strip()
                
                # Boş satırlar
                if not stripped:
                    results['code_stats']['blank_lines'] += 1
                    continue
                
                # Çok satırlı string kontrolü
                if '"""' in line or "'''" in line:
                    if not in_multiline_string:
                        in_multiline_string = True
                        string_delimiter = '"""' if '"""' in line else "'''"
                    elif string_delimiter in line:
                        in_multiline_string = False
                        string_delimiter = None
                    results['code_stats']['docstring_lines'] += 1
                elif in_multiline_string:
                    results['code_stats']['docstring_lines'] += 1
                # Yorum satırları
                elif stripped.startswith('#'):
                    results['code_stats']['comment_lines'] += 1
                # Kod satırları
                else:
                    results['code_stats']['code_lines'] += 1

            # AST ile analiz
            try:
                tree = ast.parse(content, filename=file_path)
                self._analyze_ast(tree, results, base_dir=base_dir)
            except SyntaxError as e:
                results['errors'].append(f"Sözdizimi hatası: {e}")
            except Exception as e:
                results['errors'].append(f"AST analizi hatası: {e}")

        except UnicodeDecodeError:
            # UTF-8 ile okuyamadıysa farklı encoding'ler dene
            encodings = ['latin1', 'cp1252', 'iso-8859-1']
            content_read = False
            
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        content = f.read()
                    content_read = True
                    break
                except:
                    continue
            
            if not content_read:
                results['errors'].append("Dosya okunamadı: Desteklenmeyen karakter kodlaması")
        except Exception as e:
            results['errors'].append(f"Dosya okuma hatası: {e}")

        return results

if __name__ == "__main__":
    print("############################################################################################")
    print("   Bu dosya doğrudan çalıştırılamaz, Python Program Yöneticisi Python Analiz modülüdür.")
    print("############################################################################################")

