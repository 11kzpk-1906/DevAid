from pathlib import Path

from rich.console import Console
from rich.table import Table

console = Console()


def _read_manifest_text(path: Path) -> str:
    """Read supported dependency manifests without executing project code."""
    manifest_names = (
        "pyproject.toml",
        "requirements.txt",
        "package.json",
        "pom.xml",
        "build.gradle",
        "Cargo.toml",
        "go.mod",
        "composer.json",
        "Gemfile",
        "pubspec.yaml",
        "Package.swift",
        "mix.exs",
    )
    contents: list[str] = []
    for name in manifest_names:
        manifest = path / name
        if manifest.is_file():
            try:
                contents.append(manifest.read_text(encoding="utf-8").lower())
            except (OSError, UnicodeError):
                continue
    return "\n".join(contents)


def _detect_frameworks(manifest_text: str) -> list[str]:
    """Identify common frameworks from dependency manifest text."""
    framework_markers = {
        "FastAPI": ("fastapi",),
        "Django": ("django",),
        "Flask": ("flask",),
        "React": ('"react"', "'react'"),
        "Next.js": ('"next"', "'next'"),
        "Vue": ('"vue"', "'vue'"),
        "Angular": ('"@angular/core"', "'@angular/core'"),
        "Svelte": ('"svelte"', "'svelte'"),
        "Express": ('"express"', "'express'"),
        "Spring Boot": ("spring-boot",),
        "Laravel": ("laravel/framework",),
        "Symfony": ("symfony/",),
        "Ruby on Rails": ("rails",),
        "Flutter": ("flutter",),
        "Gin": ("github.com/gin-gonic/gin",),
        "Fiber": ("github.com/gofiber/fiber",),
        "Axum": ("axum",),
        "Actix Web": ("actix-web",),
        "ASP.NET Core": ("microsoft.aspnetcore",),
        "Ktor": ("io.ktor",),
    }
    return [
        framework
        for framework, markers in framework_markers.items()
        if any(marker in manifest_text for marker in markers)
    ]


def _detect_package_managers(path: Path) -> list[str]:
    """Identify package managers from their lockfiles."""
    lockfiles = {
        "uv": ("uv.lock",),
        "Poetry": ("poetry.lock",),
        "Pipenv": ("Pipfile.lock",),
        "npm": ("package-lock.json", "npm-shrinkwrap.json"),
        "pnpm": ("pnpm-lock.yaml",),
        "Yarn": ("yarn.lock",),
        "Bun": ("bun.lock", "bun.lockb"),
        "Cargo": ("Cargo.lock",),
        "Go modules": ("go.sum",),
        "Composer": ("composer.lock",),
        "Bundler": ("Gemfile.lock",),
        "Pub": ("pubspec.lock",),
        "Swift Package Manager": ("Package.resolved",),
        "Mix": ("mix.lock",),
        "Gradle": ("gradle.lockfile",),
        "NuGet": ("packages.lock.json",),
    }
    return [
        manager
        for manager, files in lockfiles.items()
        if any((path / filename).is_file() for filename in files)
    ]


# Source extensions provide language detection even when a project has no
# conventional manifest (for example, a single-file script or a static site).
_SOURCE_LANGUAGE_EXTENSIONS: dict[str, tuple[str, ...]] = {
    "Python": (".py", ".pyw", ".pyi"),
    "JavaScript": (".js", ".jsx", ".mjs", ".cjs"),
    "TypeScript": (".ts", ".tsx", ".mts", ".cts"),
    "Java": (".java",),
    "Kotlin": (".kt", ".kts"),
    "Scala": (".scala", ".sc"),
    "Groovy": (".groovy", ".gradle"),
    "C": (".c", ".h"),
    "C++": (".cc", ".cpp", ".cxx", ".hpp", ".hh", ".hxx"),
    "C# / .NET": (".cs", ".fs", ".fsx", ".vb"),
    "Go": (".go",),
    "Rust": (".rs",),
    "PHP": (".php", ".phtml"),
    "Ruby": (".rb", ".rake"),
    "Swift": (".swift",),
    "Objective-C": (".m", ".mm"),
    "Dart": (".dart",),
    "Elixir": (".ex", ".exs"),
    "Erlang": (".erl", ".hrl"),
    "Clojure": (".clj", ".cljs", ".cljc", ".edn"),
    "Haskell": (".hs", ".lhs"),
    "OCaml": (".ml", ".mli"),
    "F#": (".fs", ".fsi"),
    "Visual Basic": (".vb",),
    "R": (".r", ".R"),
    "Julia": (".jl",),
    "Lua": (".lua",),
    "Perl": (".pl", ".pm"),
    "PowerShell": (".ps1", ".psm1", ".psd1"),
    "Shell": (".sh", ".bash", ".zsh", ".fish"),
    "Batch": (".bat", ".cmd"),
    "SQL": (".sql",),
    "HTML": (".html", ".htm"),
    "CSS": (".css", ".scss", ".sass", ".less"),
    "Svelte": (".svelte",),
    "Vue": (".vue",),
    "Astro": (".astro",),
    "XML": (".xml", ".xsl", ".xslt"),
    "YAML": (".yaml", ".yml"),
    "JSON": (".json", ".jsonc"),
    "Markdown": (".md", ".mdx"),
    "Solidity": (".sol",),
    "Move": (".move",),
    "GDScript": (".gd",),
    "Zig": (".zig",),
    "Nim": (".nim",),
    "Crystal": (".cr",),
    "D": (".d",),
    "Fortran": (".f", ".for", ".f90", ".f95"),
    "COBOL": (".cob", ".cbl"),
    "Assembly": (".asm", ".s"),
    "V": (".v",),
    "Verilog": (".v", ".sv"),
    "SystemVerilog": (".sv",),
    "VHDL": (".vhd", ".vhdl"),
    "Prolog": (".pl", ".pro"),
    "Scheme": (".scm", ".ss"),
    "Racket": (".rkt",),
    "Lisp": (".lisp", ".lsp"),
    "Tcl": (".tcl",),
    "Awk": (".awk",),
    "Puppet": (".pp",),
    "Terraform": (".tf", ".tfvars"),
    "HCL": (".hcl",),
    "Bash": (".bash",),
    "Make": (".mk",),
    "Dockerfile": (".dockerfile",),

    # Additional compiled, functional, scientific, query, and domain-specific languages.
    "ABAP": (".abap",),
    "Ada": (".adb", ".ads",),
    "Agda": (".agda",),
    "Apex": (".cls", ".trigger"),
    "APL": (".apl", ".aplf"),
    "Assembly (x86/x64/ARM)": (".asm", ".s", ".S", ".inc"),
    "AWK": (".awk",),
    "Ballerina": (".bal",),
    "BASIC": (".bas", ".basic"),
    "Bash": (".bash",),
    "BCPL": (".b",),
    "Bicep": (".bicep",),
    "Blockly": (".blockly",),
    "Boo": (".boo",),
    "CMake": (".cmake",),
    "COBOL": (".cob", ".cbl", ".cpy"),
    "CoffeeScript": (".coffee",),
    "Common Lisp": (".lisp", ".lsp", ".cl"),
    "CUDA": (".cu", ".cuh"),
    "D": (".d",),
    "Dhall": (".dhall",),
    "Eiffel": (".e",),
    "Elm": (".elm",),
    "Emacs Lisp": (".el",),
    "Forth": (".forth", ".fth"),
    "Fortran": (".f", ".for", ".f77", ".f90", ".f95", ".f03", ".f08"),
    "GAMS": (".gms",),
    "GAP": (".g", ".gap"),
    "Gherkin": (".feature",),
    "GLSL": (".glsl", ".vert", ".frag", ".geom", ".tesc", ".tese", ".comp"),
    "Gnuplot": (".gp", ".gnuplot"),
    "GraphQL": (".graphql", ".gql"),
    "Hack": (".hack",),
    "Haxe": (".hx",),
    "HCL / Terraform": (".hcl", ".tf", ".tfvars"),
    "Idris": (".idr", ".lidr"),
    "J": (".ijs",),
    "Jade / Pug": (".jade", ".pug"),
    "JASS": (".j",),
    "JCL": (".jcl",),
    "Jinja": (".jinja", ".jinja2", ".j2"),
    "JSON5": (".json5",),
    "JSONL": (".jsonl",),
    "K": (".k",),
    "LabVIEW": (".vi", ".lvproj"),
    "Lean": (".lean",),
    "Less": (".less",),
    "LilyPond": (".ly",),
    "Liquid": (".liquid",),
    "Logtalk": (".lgt",),
    "M4": (".m4",),
    "Make": (".mk",),
    "MATLAB": (".matlab",),
    "Mercury": (".m",),
    "Meson": (".meson",),
    "Modelica": (".mo",),
    "Modula-2": (".mod", ".def"),
    "Nim": (".nim", ".nims"),
    "Nix": (".nix",),
    "NSIS": (".nsi", ".nsh"),
    "Objective-J": (".j",),
    "OpenCL": (".cl",),
    "OpenQASM": (".qasm",),
    "Oz": (".oz",),
    "Pascal": (".pas", ".pp"),
    "Perl": (".pl", ".pm", ".t"),
    "PL/SQL": (".pls", ".plsql"),
    "PowerBuilder": (".pbl", ".srw", ".sru"),
    "Processing": (".pde",),
    "Prolog": (".pro", ".pl"),
    "PureScript": (".purs",),
    "Q#": (".qs",),
    "Raku": (".raku", ".rakumod", ".p6"),
    "Reason": (".re", ".rei"),
    "ReScript": (".res", ".resi"),
    "REXX": (".rexx", ".rex"),
    "Robot Framework": (".robot",),
    "Rocq / Coq": (".v",),
    "SAS": (".sas",),
    "Sass": (".sass",),
    "Scala": (".scala", ".sc"),
    "Scheme": (".scm", ".ss", ".sld"),
    "Scratch": (".sb3",),
    "Solidity": (".sol",),
    "SPARQL": (".rq", ".sparql"),
    "Stata": (".do", ".ado"),
    "Standard ML": (".sml", ".sig"),
    "Stylus": (".styl",),
    "SuperCollider": (".scd",),
    "SystemVerilog": (".sv", ".svh"),
    "Tcl": (".tcl",),
    "TeX": (".tex", ".sty", ".cls"),
    "Vala": (".vala", ".vapi"),
    "Verilog": (".v", ".vh"),
    "VHDL": (".vhd", ".vhdl"),
    "WebAssembly": (".wat", ".wast"),
    "Wolfram Language": (".wl", ".wls"),
    "XQuery": (".xq", ".xquery"),
    "XSLT": (".xslt", ".xsl"),
    "Zig": (".zig",),
    "Zsh": (".zsh",),
}


def _detect_languages(path: Path) -> list[str]:
    """Detect project languages from manifests and source-file extensions."""
    markers = {
        "Python": ["pyproject.toml", "requirements.txt", "setup.py", "Pipfile"],
        "JavaScript": ["package.json"],
        "Rust": ["Cargo.toml"],
        "Go": ["go.mod"],
        "Java": ["pom.xml", "build.gradle", "build.gradle.kts"],
        "Kotlin": ["build.gradle.kts", "settings.gradle.kts"],
        "PHP": ["composer.json"],
        "Ruby": ["Gemfile"],
        "Dart": ["pubspec.yaml"],
        "Swift": ["Package.swift"],
        "Elixir": ["mix.exs"],
        "C# / .NET": ["*.csproj", "*.sln"],
        "C / C++": ["CMakeLists.txt", "Makefile"],
    }
    detected = {
        language
        for language, files in markers.items()
        if any((path / file).exists() for file in files)
        or any(any(path.glob(file)) for file in files if "*" in file)
    }

    skipped = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build"}
    for source in path.rglob("*"):
        if not source.is_file() or any(part in skipped for part in source.parts):
            continue
        suffix = source.suffix
        for language, extensions in _SOURCE_LANGUAGE_EXTENSIONS.items():
            if suffix in extensions:
                detected.add(language)
    # C# and F# source files are both .NET ecosystem indicators.
    if "F#" in detected:
        detected.add("C# / .NET")
    return sorted(detected)


def analyze_project(path: Path) -> None:
    """Analyze a project's languages, frameworks, and structure."""
    if not path.exists() or not path.is_dir():
        console.print("[bold red]Error:[/bold red] Invalid project directory.")
        raise SystemExit(1)

    detected = _detect_languages(path)
    manifest_text = _read_manifest_text(path)
    frameworks = _detect_frameworks(manifest_text)
    package_managers = _detect_package_managers(path)

    table = Table(title=f"DevAid Project Analysis — {path.resolve().name}")
    table.add_column("Check", style="cyan")
    table.add_column("Result", style="green")

    table.add_row("Project type", ", ".join(detected) if detected else "Unknown")
    table.add_row("Frameworks", ", ".join(frameworks) if frameworks else "Not detected")
    table.add_row(
        "Package managers",
        ", ".join(package_managers) if package_managers else "Not detected",
    )
    table.add_row("README", "Found" if (path / "README.md").exists() else "Missing")
    table.add_row("Git repository", "Found" if (path / ".git").exists() else "Not found")

    console.print(table)