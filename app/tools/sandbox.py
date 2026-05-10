import os
from dotenv import load_dotenv
load_dotenv()
from e2b_code_interpreter import Sandbox

class SandboxResult:
    def __init__(self, stdout: str, stderr: str, exit_code: int):
        self.stdout = stdout
        self.stderr = stderr
        self.exit_code = exit_code

def run_python_code(code: str, timeout: int = 30) -> SandboxResult:
    """Runs a Python snippet securely using the E2B Code Interpreter Sandbox."""
    try:
        with Sandbox(api_key=os.getenv("E2B_API_KEY")) as sandbox:
            execution = sandbox.run_code(code, timeout=timeout)
            
            stdout = "\n".join([log.line for log in execution.logs.stdout]) if execution.logs.stdout else ""
            stderr = "\n".join([log.line for log in execution.logs.stderr]) if execution.logs.stderr else ""
            
            exit_code = 1 if execution.error else 0
            if execution.error:
                stderr += f"\n{execution.error.name}: {execution.error.value}\n{execution.error.traceback}"
                
            return SandboxResult(stdout, stderr, exit_code)
    except Exception as e:
        return SandboxResult("", str(e), -1)
