import subprocess
import sys

def run_in_sandbox(code_string, timeout=3):
    """
    Executes Python code in an isolated subprocess with a timeout and restricted file system access.
    """
    runner_script = """import sys, builtins, traceback
def _restricted(*args, **kwargs):
    raise PermissionError("Access Denied: File system access is restricted in this sandboxed environment.")

# Save original exec for the sandbox runner itself
_original_exec = builtins.exec

# Restrict dangerous built-ins
builtins.open = _restricted
builtins.eval = _restricted
builtins.exec = _restricted
sys.modules['os'] = None
sys.modules['subprocess'] = None
sys.modules['shutil'] = None

user_code = sys.stdin.read()
try:
    # Execute user code from stdin, matching original line numbers for tracebacks
    compiled_code = compile(user_code, "<string>", "exec")
    _original_exec(compiled_code, {'__builtins__': builtins.__dict__})
except Exception:
    traceback.print_exc()
"""
    
    try:
        # Run standard python ignoring environment (-I), feeding user code through stdin
        result = subprocess.run(
            [sys.executable, "-I", "-c", runner_script],
            input=code_string,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        
        output = result.stdout
        error = result.stderr
        
        final_output = output
        if error:
            final_output += f"\n--- Errors ---\n{error}"
            
        if not final_output.strip():
            final_output = "Code executed successfully with no output."
            
        return final_output

    except subprocess.TimeoutExpired:
        return "Execution Error: Code exceeded the maximum execution time of 3 seconds (Timeout)."
    except Exception as e:
        return f"Sandbox Error: {str(e)}"
