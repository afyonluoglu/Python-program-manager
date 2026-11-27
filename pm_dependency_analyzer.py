# -*- coding: utf-8 -*-

import os
import ast
import sys
import re
import subprocess
from typing import Dict, List, Set

# Modern alternatif: importlib.metadata (Python 3.8+)
try:
    from importlib.metadata import distributions
    METADATA_AVAILABLE = True
except ImportError:
    # Python 3.7 ve altı için fallback
    METADATA_AVAILABLE = False


class DependencyAnalyzer:
    """Proje bağımlılıklarını (builtin, stdlib, yüklü ve eksik paketler) analiz eder."""

    def __init__(self):
        self.builtin_modules = set(sys.builtin_module_names)
        self.stdlib_modules = self._get_stdlib_modules()
        self.installed_packages = self._get_installed_packages()
        
        # Import name'den package name'e mapping
        self.import_to_package_mapping = {
            'PIL': 'Pillow',
            'fitz': 'PyMuPDF', 
            'tabula': 'tabula-py',
            'cv2': 'opencv-python',
            'skimage': 'scikit-image',
            'sklearn': 'scikit-learn',
            'yaml': 'PyYAML',
            'requests_oauthlib': 'requests-oauthlib',
            'bs4': 'beautifulsoup4',
            'dateutil': 'python-dateutil',
            'psutil': 'psutil',
            'magic': 'python-magic',
            'dotenv': 'python-dotenv',
            'jwt': 'PyJWT',
            'serial': 'pyserial',
            'win32api': 'pywin32',
            'win32con': 'pywin32',
            'win32gui': 'pywin32',
            'pywintypes': 'pywin32'
        }

    def analyze_project_dependencies(self, project_files: List[str]) -> Dict:
        """Proje dosyalarındaki tüm bağımlılıkları analiz et"""
        all_imports = set()
        missing_packages = set()
        installed_packages = set()
        builtin_used = set()
        stdlib_used = set()
        
        # Proje dizinlerini ve yerel modül isimlerini belirle
        project_dirs = set()
        local_modules = set()
        
        # Ana proje dizini (tüm dosyaların ortak üst dizini)
        if project_files:
            base_dir = os.path.dirname(project_files[0])
        else:
            base_dir = ""
        
        for file_path in project_files:
            project_dirs.add(os.path.dirname(file_path))
            # Dosya adını .py uzantısız al (yerel modül adı)
            module_name = os.path.splitext(os.path.basename(file_path))[0]
            if module_name != '__init__':  # __init__.py dosyalarını hariç tut
                local_modules.add(module_name)
        
        # Alt klasörlerdeki tüm Python dosyalarını da yerel modül olarak ekle
        if base_dir:
            for root, dirs, files in os.walk(base_dir):
                # __pycache__, .git, venv gibi klasörleri atla
                dirs[:] = [d for d in dirs if d not in ['__pycache__', '.git', '.vscode', 'venv', '.venv', 'env', '__pypackages__']]
                
                for file in files:
                    if file.endswith('.py') and file != '__init__.py':
                        module_name = os.path.splitext(file)[0]
                        local_modules.add(module_name)
                
                # Alt klasör isimlerini de yerel modül olarak ekle (paket olabilirler)
                for dir_name in dirs:
                    local_modules.add(dir_name)
        
        # Her dosyadan import'ları çıkar
        for file_path in project_files:
            try:
                file_imports = self._extract_imports_from_file(file_path)
                all_imports.update(file_imports)
            except Exception as e:
                print(f"❗ Import analizi hatası {file_path}: {e}")
        
        # Import'ları kategorize et
        for import_name in all_imports:
            # Yerel modül kontrolü
            if import_name in local_modules:
                continue  # Yerel modülleri atla
            
            # Yerel dizin/klasör kontrolü - recursive arama ile
            is_local_module = self._is_local_module(import_name, base_dir, project_dirs)
            
            if is_local_module:
                continue  # Yerel modülleri/klasörleri atla
            
            # Kategorize et
            if self._is_builtin(import_name):
                builtin_used.add(import_name)
            elif self._is_stdlib(import_name):
                stdlib_used.add(import_name)
            elif self._is_installed(import_name):
                installed_packages.add(import_name)
            else:
                missing_packages.add(import_name)
        
        return {
            'all_imports': sorted(all_imports),
            'builtin_modules': sorted(builtin_used),
            'stdlib_modules': sorted(stdlib_used),
            'installed_packages': sorted(installed_packages),
            'missing_packages': sorted(missing_packages),
            'requirements': self._generate_requirements(installed_packages),
            'pip_install_command': self._generate_pip_command(missing_packages)
        }
    
    def _is_local_module(self, import_name: str, base_dir: str, project_dirs: set) -> bool:
        """Import'ın yerel bir modül olup olmadığını kontrol eder - alt klasörler dahil."""
        if not base_dir:
            return False
            
        # Önce direkt proje dizinlerinde ara
        for project_dir in project_dirs:
            # .py dosyası var mı kontrol et
            potential_file = os.path.join(project_dir, f"{import_name}.py")
            if os.path.exists(potential_file):
                return True
            
            # Klasör ve __init__.py dosyası var mı kontrol et
            potential_package = os.path.join(project_dir, import_name)
            if os.path.isdir(potential_package):
                return True
        
        # Alt klasörlerde recursive arama yap
        for root, dirs, files in os.walk(base_dir):
            # __pycache__, .git, venv gibi klasörleri atla
            dirs[:] = [d for d in dirs if d not in ['__pycache__', '.git', '.vscode', 'venv', '.venv', 'env', '__pypackages__']]
            
            # .py dosyası ara
            target_file = f"{import_name}.py"
            if target_file in files:
                return True
            
            # Klasör olarak ara
            if import_name in dirs:
                return True
        
        return False
    
    def _extract_imports_from_file(self, file_path: str) -> Set[str]:
        """Dosyadan import'ları çıkar"""
        imports = set()
        
        # utf-8-sig: BOM karakterini otomatik olarak kaldırır
        with open(file_path, 'r', encoding='utf-8-sig') as f:
            try:
                tree = ast.parse(f.read())
                
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        for name in node.names:
                            module_name = name.name.split('.')[0]
                            imports.add(module_name)
                    elif isinstance(node, ast.ImportFrom):
                        if node.module:
                            module_name = node.module.split('.')[0]
                            imports.add(module_name)
                            
            except SyntaxError:
                # AST parsing başarısızsa regex fallback
                f.seek(0)
                content = f.read()
                imports.update(self._regex_import_extraction(content))
        
        return imports
    
    def _regex_import_extraction(self, content: str) -> Set[str]:
        """Regex ile import çıkarma (fallback)"""
        import re
        imports = set()
          # import module_name
        import_pattern = r'^import\s+([a-zA-Z_][a-zA-Z0-9_]*)'
        imports.update(re.findall(import_pattern, content, re.MULTILINE))
        
        # from module_name import ...
        from_pattern = r'^from\s+([a-zA-Z_][a-zA-Z0-9_]*)\s+import'
        imports.update(re.findall(from_pattern, content, re.MULTILINE))
        
        return imports
    
    def _get_stdlib_modules(self) -> Set[str]:
        """Standart kütüphane modüllerini al"""
        stdlib = set()
        
        # Dinamik stdlib modüllerini al
        try:
            import sys
            import pkgutil
            
            # Builtin modüller zaten self.builtin_modules'te var
            # Standart kütüphane yollarını bul
            stdlib_paths = []
            for path in sys.path:
                if path and 'site-packages' not in path and 'dist-packages' not in path:
                    if 'lib' in path or 'python' in path.lower():
                        stdlib_paths.append(path)
            
            # pkgutil ile standart modülleri tara
            for importer, modname, ispkg in pkgutil.iter_modules(stdlib_paths):
                if not modname.startswith('_'):  # Private modülleri atla
                    stdlib.add(modname)
                    
        except Exception as e:
            print(f"❗ Dinamik stdlib taraması başarısız: {e}")

        # Bilinen Python standart kütüphane modülleri (fallback)
        known_stdlib = {
            'os', 'sys', 'json', 'datetime', 'time', 'math', 'random',
            'collections', 'itertools', 'functools', 'operator', 're',
            'string', 'io', 'pathlib', 'glob', 'shutil', 'tempfile',
            'subprocess', 'threading', 'multiprocessing', 'queue',
            'socket', 'urllib', 'http', 'email', 'html', 'xml',
            'sqlite3', 'csv', 'configparser', 'logging', 'unittest',
            'argparse', 'getopt', 'warnings', 'contextlib', 'weakref',
            'copy', 'pickle', 'shelve', 'marshal', 'dbm', 'zlib',
            'gzip', 'bz2', 'lzma', 'zipfile', 'tarfile', 'hashlib',
            'hmac', 'secrets', 'ssl', 'base64', 'binascii', 'struct',
            'codecs', 'unicodedata', 'stringprep', 'readline', 'rlcompleter',
            'pprint', 'reprlib', 'enum', 'types', 'inspect', 'importlib',
            'pkgutil', 'modulefinder', 'runpy', 'gc', 'dis', 'atexit',
            'traceback', 'faulthandler', 'pdb', 'profile', 'cProfile',
            'timeit', 'trace', 'ast', 'symtable', 'symbol', 'token',
            'keyword', 'tokenize', 'tabnanny', 'pyclbr', 'py_compile',
            'compileall', 'zipapp', 'venv', 'tkinter', 'turtle', 'colorsys',
            'decimal', 'fractions', 'statistics', 'calendar', 'locale',
            'gettext', 'optparse', 'shlex', 'cmd', 'pydoc',
            # Ek standart kütüphane modülleri
            'ctypes', 'fnmatch', 'platform', 'typing', 'dataclasses',
            'asyncio', 'concurrent', 'selectors', 'signal', 'errno',
            'mmap', 'resource', 'sysconfig', 'distutils', 'site',
            'heapq', 'bisect', 'array', 'textwrap', 'difflib', 'pstats', 
            'linecache', 'fileinput', 'stat', 'filecmp', 'macpath', 
            'ntpath', 'posixpath', 'genericpath', 'getpass', 'curses', 
            'msvcrt', 'winreg', 'winsound', 'msilib', '_winapi', 'audioop', 
            'aifc', 'sunau', 'wave', 'chunk', 'sndhdr', 'imghdr',
            'mailcap', 'mailbox', 'mimetypes', 'quopri', 'uu', 'binhex',
            'xdrlib', 'netrc', 'robotparser', 'cgi', 'cgitb',
            'wsgiref', 'socketserver', 'webbrowser', 'formatter',
            # Yaygın ek modüller
            'antigravity', 'this', 'uuid', 'ipaddress', 'smtplib', 'ftplib',
            'telnetlib', 'imaplib', 'poplib', 'nntplib', 'socketserver',
            'http.server', 'http.client', 'http.cookies', 'http.cookiejar',
            'urllib.parse', 'urllib.request', 'urllib.response', 'urllib.error',
            'html.parser', 'html.entities', 'xml.etree', 'xml.dom', 'xml.sax',            'xml.parsers', 'email.mime', 'email.header', 'email.utils',
            'test', 'distutils', 'lib2to3', 'ensurepip'
        }
        
        stdlib.update(known_stdlib)
        return stdlib
    
    def _get_installed_packages(self) -> Dict[str, str]:
        """Yüklü paketleri al"""
        installed = {}
        
        try:
            # pip list ile yüklü paketleri al
            result = subprocess.run(['pip', 'list'], capture_output=True, text=True)
            lines = result.stdout.split('\n')[2:]  # Header'ları atla
            
            for line in lines:
                if line.strip():
                    parts = line.split()
                    if len(parts) >= 2:
                        package_name = parts[0].lower()
                        version = parts[1]
                        installed[package_name] = version
        except:
            # Modern importlib.metadata ile fallback (Python 3.8+)
            if METADATA_AVAILABLE:
                try:
                    for dist in distributions():
                        installed[dist.metadata['name'].lower()] = dist.version
                except:
                    pass
            else:
                # Daha eski Python sürümleri için temel fallback
                pass
        
        return installed
    
    def _is_builtin(self, module_name: str) -> bool:
        """Builtin modül mü?"""
        return module_name in self.builtin_modules
    
    def _is_stdlib(self, module_name: str) -> bool:
        """Standart kütüphane modülü mü?"""
        return module_name in self.stdlib_modules
    
    def _is_installed(self, module_name: str) -> bool:
        """Yüklü paket mi?"""
        # Önce direkt import name'i kontrol et
        if module_name.lower() in self.installed_packages:
            return True
        
        # Eğer mapping'de varsa, asıl package name'i kontrol et
        if module_name in self.import_to_package_mapping:
            actual_package = self.import_to_package_mapping[module_name]
            return actual_package.lower() in self.installed_packages
        
        return False
    
    def _generate_requirements(self, packages: Set[str]) -> List[str]:
        """requirements.txt formatında liste oluştur"""
        requirements = []
        
        for package in sorted(packages):
            # Mapping'de varsa asıl package name'i al
            actual_package = self.import_to_package_mapping.get(package, package)
            actual_package_lower = actual_package.lower()
            
            if actual_package_lower in self.installed_packages:
                version = self.installed_packages[actual_package_lower]
                requirements.append(f"{actual_package}=={version}")
            else:
                requirements.append(actual_package)
        
        return requirements
    
    def _generate_pip_command(self, missing_packages: Set[str]) -> str:
        """Eksik paketler için pip install komutu"""
        if missing_packages:
            # Missing packages'ı mapping'e göre asıl package isimlerine çevir
            actual_packages = []
            for package in sorted(missing_packages):
                actual_package = self.import_to_package_mapping.get(package, package)
                actual_packages.append(actual_package)
            
            packages = ' '.join(actual_packages)
            return f"pip install {packages}"
        return ""
    
    def generate_requirements_file(self, project_path: str, requirements: List[str]):
        """requirements.txt dosyası oluştur"""
        req_file_path = os.path.join(project_path, 'requirements.txt')
        
        with open(req_file_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(requirements))
        
        return req_file_path
