"""Tests for ugly_scan. Run from scripts/: python -m pytest -q tests"""
import os
import subprocess
import sys

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(*args):
    return subprocess.run([sys.executable, os.path.join(SCRIPTS, "ugly_scan.py"), *args], capture_output=True, text=True)


def test_repo_inside_a_build_folder_is_still_scanned(tmp_path):
    repo = tmp_path / "build" / "app"  # repo clonado dentro de ~/build/
    (repo / "src").mkdir(parents=True)
    (repo / "dist").mkdir()
    (repo / "src" / "Home.tsx").write_text("export const H = () => <Text>Loading...</Text>;\n")
    (repo / "dist" / "bundle.js").write_text("x = <Text>Loading</Text>;\n")
    result = run(str(repo))
    assert result.returncode == 0, result.stderr
    assert "src/Home.tsx:1" in result.stdout and "dist/" not in result.stdout


def test_zero_files_scanned_is_an_error_not_clean(tmp_path):
    (tmp_path / "README.md").write_text("nada\n")
    result = run(str(tmp_path))
    assert result.returncode == 2
    assert "nenhum arquivo" in result.stderr and "0 pistas" not in result.stdout


def test_form_in_plain_scrollview_is_flagged_and_keyboard_aware_is_not(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "Edit.tsx").write_text(
        "<ScrollView>\n  <TextInput value={bio} onChangeText={setBio} />\n</ScrollView>\n")
    (tmp_path / "src" / "Ok.tsx").write_text(
        "<KeyboardAwareScrollView bottomOffset={24}>\n  <TextInput value={v} />\n</KeyboardAwareScrollView>\n")
    result = run(str(tmp_path))
    assert "keyboard-covers-field" in result.stdout
    assert "src/Edit.tsx" in result.stdout and "src/Ok.tsx" not in result.stdout


def test_fake_input_and_plus_that_adds_blank_row(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "Courses.tsx").write_text(
        '<TextInput\n  placeholder="Novo curso..."\n  editable={false}\n  style={s.input}\n/>\n'
        '<TouchableOpacity onPress={() => appendCourse({ value: "" })} />\n')
    (tmp_path / "src" / "Locked.tsx").write_text(
        '<TextInput value={email} editable={false} placeholder="E-mail" />\n')
    result = run(str(tmp_path))
    assert "fake-input" in result.stdout and "src/Locked.tsx" not in result.stdout
    assert "append-empty-row" in result.stdout and "src/Courses.tsx:6" in result.stdout
