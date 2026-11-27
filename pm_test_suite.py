# -*- coding: utf-8 -*-

import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch

import pm_aux_dialogs
from pm_python_analyzer import PythonAnalyzer


class TestFolderProperties(unittest.TestCase):
    """show_folder_properties fonksiyonu için izole regresyon testleri."""

    def test_show_folder_properties_includes_md_stats(self):
        """MD dosyaları için dosya sayısı, toplam boyut ve satır sayısını doğrular."""
        with tempfile.TemporaryDirectory() as tmpdir:
            py_path = os.path.join(tmpdir, "sample.py")
            html_path = os.path.join(tmpdir, "index.html")
            md1_path = os.path.join(tmpdir, "README.md")
            md2_path = os.path.join(tmpdir, "notes.MD")

            with open(py_path, "w", encoding="utf-8") as f:
                f.write("print('hi')\n")
            with open(html_path, "w", encoding="utf-8") as f:
                f.write("<h1>Test</h1>\n")
            with open(md1_path, "w", encoding="utf-8") as f:
                f.write("# Baslik\nSatir 2\n")
            with open(md2_path, "w", encoding="utf-8") as f:
                f.write("Tek satir")

            expected_md_size = os.path.getsize(md1_path) + os.path.getsize(md2_path)
            expected_md_size_str = pm_aux_dialogs.format_file_size(expected_md_size)

            mock_app = MagicMock()
            mock_app.db.get_global_exclusion_list.return_value = ""

            with patch("pm_aux_dialogs.messagebox.showinfo") as mock_showinfo:
                pm_aux_dialogs.show_folder_properties(mock_app, tmpdir)

            mock_showinfo.assert_called_once()
            title, message = mock_showinfo.call_args[0]
            self.assertEqual(title, "Klasör Özellikleri")
            self.assertIn("HTML Dosya Sayısı: 1", message)
            self.assertIn("MD Dosya Sayısı: 2", message)
            self.assertIn(f"Toplam MD Boyutu: {expected_md_size_str}", message)
            # count_lines_in_a_file her dosya için satır sayısına +1 ekler: (2+1) + (1+1) = 5
            self.assertIn("Toplam MD Satır Sayısı: 5", message)
            self.assertIn("Toplam HTML Satır Sayısı: 2\n\nMD Dosya Sayısı: 2", message)

    def test_show_folder_properties_omits_md_when_no_md_files(self):
        """Klasörde MD dosyası yoksa MD istatistik bloğunun eklenmediğini doğrular."""
        with tempfile.TemporaryDirectory() as tmpdir:
            py_path = os.path.join(tmpdir, "only.py")
            with open(py_path, "w", encoding="utf-8") as f:
                f.write("x = 1\n")

            mock_app = MagicMock()
            mock_app.db.get_global_exclusion_list.return_value = ""

            with patch("pm_aux_dialogs.messagebox.showinfo") as mock_showinfo:
                pm_aux_dialogs.show_folder_properties(mock_app, tmpdir)

            _, message = mock_showinfo.call_args[0]
            self.assertNotIn("MD Dosya Sayısı:", message)
            self.assertNotIn("Toplam MD Boyutu:", message)
            self.assertNotIn("Toplam MD Satır Sayısı:", message)


class TestPythonAnalyzerDiscovery(unittest.TestCase):
    """PythonAnalyzer çok klasörlü paket keşfi ve import kategorizasyonu için izole testler."""

    def test_discovers_nested_packages_submodules_and_relative_imports(self):
        """Alt klasörlü paketlerde __init__.py engelini aşarak tüm bağlı dosyaları bulduğunu doğrular."""
        with tempfile.TemporaryDirectory() as tmpdir:
            os.makedirs(os.path.join(tmpdir, "pkg_core"))
            os.makedirs(os.path.join(tmpdir, "pkg_ui", "dialogs"))
            os.makedirs(os.path.join(tmpdir, "pkg_reexport"))
            os.makedirs(os.path.join(tmpdir, "pkg_tests"))

            files = {
                "main.py": (
                    "from pkg_core.engine import run_engine\n"
                    "from pkg_ui.dialogs.copy_dialog import CopyDialog\n"
                    "from pkg_reexport import exported_helper\n"
                ),
                os.path.join("pkg_core", "__init__.py"): "",
                os.path.join("pkg_core", "engine.py"): (
                    "from . import helpers\n"
                    "from .utils import format_val\n"
                    "def run_engine():\n    return helpers.check() and format_val()\n"
                ),
                os.path.join("pkg_core", "helpers.py"): "def check():\n    return True\n",
                os.path.join("pkg_core", "utils.py"): "def format_val():\n    return 'ok'\n",
                os.path.join("pkg_ui", "__init__.py"): "",
                os.path.join("pkg_ui", "dialogs", "__init__.py"): "",
                os.path.join("pkg_ui", "dialogs", "copy_dialog.py"): (
                    "from pkg_core import utils\n"
                    "from ..shared import theme_color\n"
                    "class CopyDialog:\n    pass\n"
                ),
                os.path.join("pkg_ui", "shared.py"): "theme_color = '#fff'\n",
                os.path.join("pkg_reexport", "__init__.py"): "from .impl import exported_helper\n",
                os.path.join("pkg_reexport", "impl.py"): "def exported_helper():\n    return 1\n",
                os.path.join("pkg_tests", "test_unused.py"): "import unittest\n",
            }
            for rel, content in files.items():
                full = os.path.join(tmpdir, rel)
                with open(full, "w", encoding="utf-8") as f:
                    f.write(content)

            main_path = os.path.join(tmpdir, "main.py")
            analyzer = PythonAnalyzer(None)
            discovered = analyzer._discover_project_files(main_path)
            rel_discovered = sorted(os.path.relpath(p, tmpdir) for p in discovered)

            expected = sorted([
                "main.py",
                os.path.join("pkg_core", "engine.py"),
                os.path.join("pkg_core", "helpers.py"),
                os.path.join("pkg_core", "utils.py"),
                os.path.join("pkg_ui", "dialogs", "copy_dialog.py"),
                os.path.join("pkg_ui", "shared.py"),
                os.path.join("pkg_reexport", "__init__.py"),
                os.path.join("pkg_reexport", "impl.py"),
            ])
            self.assertEqual(rel_discovered, expected)

    def test_categorizes_local_package_imports_as_user_defined(self):
        """Alt paket importlarının third_party yerine user_defined olarak sınıflandırıldığını doğrular."""
        with tempfile.TemporaryDirectory() as tmpdir:
            os.makedirs(os.path.join(tmpdir, "pkg_core"))
            with open(os.path.join(tmpdir, "pkg_core", "__init__.py"), "w", encoding="utf-8") as f:
                f.write("")
            with open(os.path.join(tmpdir, "pkg_core", "worker.py"), "w", encoding="utf-8") as f:
                f.write("import dataclasses\ndef work():\n    return 1\n")
            main_path = os.path.join(tmpdir, "main.py")
            with open(main_path, "w", encoding="utf-8") as f:
                f.write("from pkg_core.worker import work\nimport some_external_lib\n")

            analyzer = PythonAnalyzer(None)
            all_files = analyzer._discover_project_files(main_path)
            results = analyzer._perform_project_analysis(main_path, all_files)

            self.assertIn("pkg_core.worker", results["project_imports"]["user_defined"])
            self.assertNotIn("pkg_core.worker", results["project_imports"]["third_party"])
            self.assertIn("some_external_lib", results["project_imports"]["third_party"])
            self.assertIn("dataclasses", results["project_imports"]["builtin"])

    def test_split_submodules_compatibility(self):
        """Alt modüllere bölünen DependencyAnalyzer ve PythonAnalyzerUIMixin uyumluluğunu doğrular."""
        from pm_dependency_analyzer import DependencyAnalyzer as SplitDepAnalyzer
        from pm_analyzer_ui import PythonAnalyzerUIMixin
        from pm_python_analyzer import DependencyAnalyzer as ReexportedDepAnalyzer

        self.assertIs(SplitDepAnalyzer, ReexportedDepAnalyzer)
        self.assertTrue(issubclass(PythonAnalyzer, PythonAnalyzerUIMixin))
        analyzer = PythonAnalyzer(None)
        for method_name in (
            "_show_analysis_results",
            "_create_project_summary_tab",
            "_create_files_tab",
            "_create_project_imports_tab",
            "_create_project_stats_tab",
            "_create_project_structure_tab",
            "_create_project_errors_tab",
        ):
            self.assertTrue(callable(getattr(analyzer, method_name, None)))

    def test_ui_dialogs_split_and_pm_prefix_convention(self):
        """ui_dialogs bölmeleme uyumluluğunu ve tüm .py dosyalarının pm_ ön ekini doğrular."""
        from pm_ui_dialogs import (
            SearchResultsWindow,
            WordSearchResultsWindow,
            GeneralSettingsWindow,
            format_file_size,
        )
        from pm_zip_dialog import ZipContentsWindow

        self.assertIsNotNone(SearchResultsWindow)
        self.assertIsNotNone(WordSearchResultsWindow)
        self.assertIsNotNone(GeneralSettingsWindow)
        self.assertIsNotNone(ZipContentsWindow)
        self.assertEqual(format_file_size(2048), "2.00 KB")

        project_dir = os.path.dirname(os.path.abspath(__file__))
        non_pm_files = [
            f for f in os.listdir(project_dir)
            if f.endswith(".py") and not f.startswith("pm_")
        ]
        self.assertEqual(non_pm_files, [])


if __name__ == "__main__":
    unittest.main()
