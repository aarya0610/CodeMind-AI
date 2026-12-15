
import json
import subprocess
import os
import re
import tempfile
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(
    title="CodeMind AI",
    description="AI Powered Code Review and Bug Detection Platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:5173",
    "https://code-mind-ai-sage.vercel.app",
],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CodeRequest(BaseModel):
    code: str
    language: str


@app.get("/")
def home():
    return {
        "message": "Welcome to CodeMind AI!",
        "status": "Backend is running successfully"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


def analyze_javascript_code(code):
    issues = []

    try:
        frontend_path = Path(__file__).resolve().parents[2] / "frontend"
        eslint_path = frontend_path / "node_modules" / "eslint" / "bin" / "eslint.js"

        if not eslint_path.exists():
            raise FileNotFoundError("ESLint is not installed.")

        result = subprocess.run(
            [
                "node",
                str(eslint_path),
                "--stdin",
                "--stdin-filename",
                "code.js",
                "--format",
                "json"
            ],
            input=code,
            capture_output=True,
            text=True,
            timeout=15,
            cwd=str(frontend_path)
        )

        if result.returncode not in (0, 1):
            raise RuntimeError("ESLint analysis failed.")

        findings = json.loads(result.stdout)

        for report in findings:
            for finding in report.get("messages", []):
                severity = "Error" if finding["severity"] == 2 else "Warning"

                issues.append({
                    "type": severity,
                    "message": finding["message"],
                    "rule": finding.get("ruleId") or "ESLint",
                    "line": finding.get("line", 0),
                    "column": finding.get("column", 0),
                    "source": "ESLint",
                    "suggestion": finding.get(
                        "message",
                        "Review this JavaScript code."
                    )
                })

    except FileNotFoundError:
        issues.append({
            "type": "Error",
            "message": "ESLint or Node.js is not installed or available.",
            "source": "System"
        })

    except subprocess.TimeoutExpired:
        issues.append({
            "type": "Error",
            "message": "JavaScript analysis timed out.",
            "source": "System"
        })

    except (json.JSONDecodeError, RuntimeError):
        issues.append({
            "type": "Error",
            "message": "Unable to complete JavaScript analysis.",
            "source": "System"
        })

    return issues




def fix_javascript_code(code):
    try:
        print("JavaScript Auto-Fix function called")

        frontend_dir = Path(__file__).resolve().parents[2] / "frontend"

        result = subprocess.run(
            [
                "cmd",
                "/c",
                "C:\\Program Files\\nodejs\\npx.cmd",
                "--no-install",
                "eslint",
                "--fix-dry-run",
                "--stdin",
                "--stdin-filename",
                "temp.js",
                "--format",
                "json"
            ],
            input=code,
            capture_output=True,
            text=True,
            timeout=20,
            cwd=frontend_dir
        )

        print("ESLint Return Code:", result.returncode)
        print("ESLint STDOUT:", result.stdout)
        print("ESLint STDERR:", result.stderr)

        if result.returncode not in (0, 1):
            return None

        import json

        if result.stdout.strip():
            eslint_result = json.loads(result.stdout)
            if eslint_result and eslint_result[0].get("output") is not None:
                return eslint_result[0]["output"]

        return code

    except (FileNotFoundError, subprocess.TimeoutExpired, json.JSONDecodeError) as error:
        print("JavaScript Auto-Fix Error:", error)
        return None



def analyze_cpp_code(code, language):
    issues = []

    extension = ".c" if language == "c" else ".cpp"

    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            source_file = Path(temp_dir) / f"code{extension}"

            source_file.write_text(code, encoding="utf-8")

            result = subprocess.run(
                [
                    "clang-tidy",
                    "--checks=clang-analyzer-*,bugprone-*,performance-*,readability-*",
                    str(source_file),
                    "--",
                    "-std=c++17" if language == "cpp" else "-std=c17"
                ],
                capture_output=True,
                text=True,
                timeout=15
            )

            output = result.stdout + result.stderr
        
            if result.returncode not in (0, 1):
                raise RuntimeError("Clang-Tidy analysis failed.")

            for line in output.splitlines():
                match = re.search(
                    r":(\d+):(\d+): (warning|error): (.+?) \[([^\]]+)\]",
                    line
                )

                if match:
                    row, column, severity, message, rule = match.groups()

                    if "file not found" in message.lower():
                        continue

                    issues.append({
                        "type": "Error" if severity == "error" else "Warning",
                        "message": message,
                        "rule": rule,
                        "line": int(row),
                        "column": int(column),
                        "source": "Clang-Tidy",
                        "suggestion": "Review this C/C++ issue and improve the code."
                    })

    except FileNotFoundError:
        issues.append({
            "type": "Error",
            "message": "Clang-Tidy is not installed or available.",
            "source": "System"
        })

    except subprocess.TimeoutExpired:
        issues.append({
            "type": "Error",
            "message": "C/C++ analysis timed out.",
            "source": "System"
        })

    except RuntimeError:
        issues.append({
            "type": "Error",
            "message": "Unable to complete C/C++ analysis.",
            "source": "System"
        })

    return issues

def fix_cpp_code(code, language):
    extension = ".c" if language == "c" else ".cpp"

    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            source_file = Path(temp_dir) / f"code{extension}"

            source_file.write_text(code, encoding="utf-8")

            result = subprocess.run(
                [
                    "clang-format",
                    str(source_file)
                ],
                capture_output=True,
                text=True,
                timeout=15
            )

            if result.returncode != 0:
                return None

            return result.stdout

    except FileNotFoundError:
        return None

    except subprocess.TimeoutExpired:
        return None

    except OSError:
        return None

def analyze_java_code(code):
    issues = []

    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            source_file = Path(temp_dir) / "Main.java"

            source_file.write_text(code, encoding="utf-8")

            result = subprocess.run(
                [
                    "javac",
                    "-Xlint:all",
                    "-d",
                    temp_dir,
                    str(source_file)
                ],
                capture_output=True,
                text=True,
                timeout=15
            )

            output = result.stdout + result.stderr

            for line in output.splitlines():
                match = re.search(
                    r"Main\.java:(\d+):\s*(error|warning):\s*(.+)",
                    line
                )

                if match:
                    row, severity, message = match.groups()

                    issues.append({
                        "type": "Error" if severity == "error" else "Warning",
                        "message": message,
                        "rule": "javac",
                        "line": int(row),
                        "column": 1,
                        "source": "Java Compiler",
                        "suggestion": (
                            "Fix the Java compilation error."
                            if severity == "error"
                            else "Review this Java compiler warning."
                        )
                    })

            if result.returncode != 0 and not issues:
                issues.append({
                    "type": "Error",
                    "message": "Java compilation failed. Check the compiler output.",
                    "source": "System"
                })

    except FileNotFoundError:
        issues.append({
            "type": "Error",
            "message": "Java compiler is not installed or available.",
            "source": "System"
        })

    except subprocess.TimeoutExpired:
        issues.append({
            "type": "Error",
            "message": "Java analysis timed out.",
            "source": "System"
        })

    return issues
def fix_java_code(code):
    try:
        result = subprocess.run(
            [
                "clang-format",
                "--assume-filename=Main.java"
            ],
            input=code,
            capture_output=True,
            text=True,
            timeout=15
        )

        if result.returncode != 0:
            return None

        return result.stdout

    except FileNotFoundError:
        return None

    except subprocess.TimeoutExpired:
        return None

    except OSError:
        return None

def fix_php_code(code):
    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            source_file = Path(temp_dir) / "code.php"

            source_file.write_text(
                code,
                encoding="utf-8"
            )

            result = subprocess.run(
                [
                    "cmd",
                    "/c",
                    r"C:\Users\DELL\AppData\Roaming\Composer\vendor\bin\php-cs-fixer.bat",
                    "fix",
                    "--using-cache=no",
                    "--no-interaction",
                    "--",
                    str(source_file)
                ],
                capture_output=True,
                text=True,
                timeout=20
            )

            if result.returncode not in (0, 8):
                print("PHP CS Fixer Error:", result.stderr)
                return None

            return source_file.read_text(
                encoding="utf-8"
            )

    except FileNotFoundError:
        return None

    except subprocess.TimeoutExpired:
        return None

    except OSError:
        return None
    
def analyze_python_code(code):
    issues = []

    try:
        result = subprocess.run(
            [
                "ruff",
                "check",
                "--select=E,F",
                "--output-format",
                "json",
                "--stdin-filename",
                "code.py",
                "-"
            ],
            input=code,
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.stdout:
            findings = json.loads(result.stdout)

            for finding in findings:
                suggestions = {
                    "F401": "Remove the unused import.",
                    "F841": "Remove the unused variable or use it.",
                    "E501": "Keep the line within the recommended length.",
                    "F811": "Remove the duplicate definition."
                }

                rule_code = finding["code"]

                if rule_code.startswith("E"):
                    severity = "Error"
                elif rule_code.startswith("F"):
                    severity = "Warning"
                else:
                    severity = "Suggestion"

                issues.append({
                    "type": severity,
                    "message": finding["message"],
                    "rule": rule_code,
                    "line": finding["location"]["row"],
                    "column": finding["location"]["column"],
                    "source": "Ruff",
                    "suggestion": suggestions.get(
                        rule_code,
                        "Review this issue and improve your code."
                    )
                })

    except FileNotFoundError:
        issues.append({
            "type": "Error",
            "message": "Ruff is not installed or not available.",
            "source": "System"
        })

    except subprocess.TimeoutExpired:
        issues.append({
            "type": "Error",
            "message": "Code analysis timed out.",
            "source": "System"
        })

    except json.JSONDecodeError:
        issues.append({
            "type": "Error",
            "message": "Unable to read Ruff analysis results.",
            "source": "System"
        })

    return issues

def analyze_php_code(code):
    issues = []

    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            source_file = Path(temp_dir) / "code.php"
            source_file.write_text(code, encoding="utf-8")

            result = subprocess.run(
                [
                    "php",
                    "-l",
                    str(source_file)
                ],
                capture_output=True,
                text=True,
                timeout=15
            )

            output = result.stdout + result.stderr

            if result.returncode != 0:
                match = re.search(
                    r"on line (\d+)",
                    output
                )

                line = int(match.group(1)) if match else 1

                issues.append({
                    "type": "Error",
                    "message": output.strip(),
                    "rule": "php-syntax",
                    "line": line,
                    "column": 1,
                    "source": "PHP",
                    "suggestion": "Check and correct the PHP syntax."
                })

    except FileNotFoundError:
        issues.append({
            "type": "Error",
            "message": "PHP is not installed or available.",
            "source": "System"
        })

    except subprocess.TimeoutExpired:
        issues.append({
            "type": "Error",
            "message": "PHP analysis timed out.",
            "source": "System"
        })

    return issues

@app.post("/review")
def review_code(request: CodeRequest):

    code = request.code
    language = request.language.lower()

    issues = []

    if not code.strip():
        return {
            "status": "error",
            "message": "Please enter some code."
        }

    # Basic checks
    if "print(" in code and language == "python":
        issues.append({
            "type": "Information",
            "message": "Print statement detected.",
            "source": "Basic Check"
        })

    if "TODO" in code:
        issues.append({
            "type": "Suggestion",
            "message": "You have a TODO comment. Consider completing it.",
            "source": "Basic Check"
        })

    # Ruff static analysis for Python
    if language == "python":
        ruff_issues = analyze_python_code(code)
        issues.extend(ruff_issues)

    
   
    # ESLint static analysis for JavaScript
    if language in ("javascript", "js"):
        eslint_issues = analyze_javascript_code(code)
        issues.extend(eslint_issues)

    # Clang-Tidy static analysis for C/C++
    if language in ("c", "cpp", "c++"):
        cpp_issues = analyze_cpp_code(
            code,
            "c" if language == "c" else "cpp"
        )
        issues.extend(cpp_issues)

    # Java static analysis
    if language.lower() == "java":
        java_issues = analyze_java_code(code)
        issues.extend(java_issues)

    # PHP static analysis
    if language.lower() == "php":
        php_issues = analyze_php_code(code)
        issues.extend(php_issues)    

    # Calculate Code Quality Score
    code_issues = [
    issue for issue in issues
    if issue.get("source") != "System"
    ]

    total_issues = len(code_issues)

    deductions = {
        "Error": 15,
        "Warning": 10,
        "Suggestion": 5,
        "Information": 0
    }

    total_deduction = sum(
    deductions.get(issue["type"], 0)
    for issue in code_issues
)

    quality_score = max(0, 100 - total_deduction)

    if quality_score >= 80:
        quality_status = "Good"
    elif quality_score >= 50:
        quality_status = "Needs Improvement"
    else:
        quality_status = "Poor"

    return {
        "status": "success",
        "language": request.language,
        "total_issues": total_issues,
        "system_issues": len(issues) - total_issues,
        "quality_score": quality_score,
        "quality_status": quality_status,
        "issues": issues,
        "message": "Code review completed successfully."
    }



@app.post("/fix")
def fix_code(request: CodeRequest):
    language = request.language.lower()

    
    # Python Auto-Fix
    if language == "python":
        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                source_file = Path(temp_dir) / "code.py"

                source_file.write_text(
                    request.code,
                    encoding="utf-8"
                )

                result = subprocess.run(
                    [
                        "ruff",
                        "check",
                        "--select=F401",
                        "--fix",
                        "--exit-zero",
                        str(source_file)
                    ],
                    capture_output=True,
                    text=True,
                    timeout=10
                )

                fixed_code = source_file.read_text(
                    encoding="utf-8"
                )

                return {
                    "status": "success",
                    "fixed_code": fixed_code,
                    "message": "Python automatic fixes applied successfully."
                }

        except FileNotFoundError:
            return {
                "status": "error",
                "message": "Ruff is not installed."
            }

        except subprocess.TimeoutExpired:
            return {
                "status": "error",
                "message": "Fix operation timed out."
            }

        except OSError as error:
            return {
                "status": "error",
                "message": str(error)
            }


    # JavaScript Auto-Fix
    if language in ("javascript", "js"):
        fixed_code = fix_javascript_code(request.code)

        if fixed_code is None:
            return {
                "status": "error",
                "message": "Unable to apply JavaScript fixes."
            }

        return {
            "status": "success",
            "fixed_code": fixed_code,
            "message": "JavaScript automatic fixes applied successfully."
        }

    # C/C++ Auto-Fix
    if language in ("c", "cpp", "c++"):
        fixed_code = fix_cpp_code(
            request.code,
            "c" if language == "c" else "cpp"
        )

        if fixed_code is None:
            return {
                "status": "error",
                "message": "Unable to apply C/C++ fixes."
            }

        return {
            "status": "success",
            "fixed_code": fixed_code,
            "message": "C/C++ automatic fixes applied successfully."
        }

        # Java Auto-Fix
    if language == "java":
        fixed_code = fix_java_code(request.code)

        if fixed_code is None:
            return {
                "status": "error",
                "message": "Unable to apply Java formatting."
            }

        return {
            "status": "success",
            "fixed_code": fixed_code,
            "message": "Java automatic formatting applied successfully."
        }

        # PHP Auto-Fix
    if language == "php":
        fixed_code = fix_php_code(request.code)

        if fixed_code is None:
            return {
                "status": "error",
                "message": "Unable to apply PHP formatting."
            }

        return {
            "status": "success",
            "fixed_code": fixed_code,
            "message": "PHP automatic formatting applied successfully."
        }
    
    return {
        "status": "error",
        "message": f"Automatic fixes are not available for {request.language} yet."
    }
