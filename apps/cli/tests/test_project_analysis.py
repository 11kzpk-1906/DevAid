from pathlib import Path

from devaid.analyzers.project import _detect_languages, _detect_package_managers


def test_detect_languages_supports_additional_ecosystems(tmp_path: Path) -> None:
    for filename in ("composer.json", "Gemfile", "api.csproj", "CMakeLists.txt"):
        (tmp_path / filename).touch()

    detected = _detect_languages(tmp_path)

    assert "PHP" in detected
    assert "Ruby" in detected
    assert "C# / .NET" in detected
    assert "C / C++" in detected


def test_detect_languages_detects_kotlin_and_java_gradle_projects(
    tmp_path: Path,
) -> None:
    (tmp_path / "build.gradle.kts").touch()

    detected = _detect_languages(tmp_path)

    assert "Java" in detected
    assert "Kotlin" in detected


def test_detect_package_managers_includes_composer_and_bundler(
    tmp_path: Path,
) -> None:
    (tmp_path / "composer.lock").touch()
    (tmp_path / "Gemfile.lock").touch()

    detected = _detect_package_managers(tmp_path)

    assert "Composer" in detected
    assert "Bundler" in detected



def test_detect_languages_from_source_extensions_without_manifests(tmp_path: Path) -> None:
    for filename in (
        "main.rs",
        "app.tsx",
        "server.go",
        "Program.cs",
        "contract.sol",
        "script.lua",
        "query.sql",
        "Main.kt",
        "index.html",
    ):
        (tmp_path / filename).touch()

    detected = _detect_languages(tmp_path)

    assert {"Rust", "TypeScript", "Go", "C# / .NET", "Solidity",
            "Lua", "SQL", "Kotlin", "HTML"} <= set(detected)


def test_detect_languages_skips_vendor_and_build_directories(tmp_path: Path) -> None:
    (tmp_path / "node_modules" / "vendor").mkdir(parents=True)
    (tmp_path / "node_modules" / "vendor" / "fake.rs").touch()
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.rs").touch()

    detected = _detect_languages(tmp_path)

    assert "Rust" in detected



def test_detects_extended_language_catalog_from_source_extensions(tmp_path: Path) -> None:
    for filename in (
        "service.abap",
        "main.adb",
        "proof.agda",
        "trigger.cls",
        "kernel.cu",
        "schema.graphql",
        "tool.nix",
        "quantum.qs",
        "module.raku",
        "query.xq",
        "shader.glsl",
        "automation.robot",
    ):
        (tmp_path / filename).touch()

    detected = set(_detect_languages(tmp_path))

    assert {
        "ABAP",
        "Ada",
        "Agda",
        "Apex",
        "CUDA",
        "GraphQL",
        "Nix",
        "Q#",
        "Raku",
        "XQuery",
        "GLSL",
        "Robot Framework",
    } <= detected
