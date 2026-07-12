import ctypes
import pathlib
import re
from typing import Dict, Tuple, Optional
import psutil
import typer
from rich.console import Console

# --- Windows Core Memory Flags ---
KERNEL32 = ctypes.windll.kernel32
PROCESS_ALL_ACCESS = 0x000F0000 | 0x00100000 | 0xFFFF

# Initialize Typer and Rich
app = typer.Typer(add_completion=False)
console = Console()


class AstroEngine:
    def __init__(self):
        self.pid: int = 0
        self.process_handle = None
        self.process_name: str = ""
        self.symbol_table: Dict[str, int] = {}

    def ntp(self, process_name: str) -> int:
        """Finds process ID by name and establishes system handle cleanly."""
        self.process_name = process_name.lower()
        for proc in psutil.process_iter(['pid', 'name']):
            if proc.info['name'] and proc.info['name'].lower() == self.process_name:
                self.pid = proc.info['pid']
                self.process_handle = KERNEL32.OpenProcess(PROCESS_ALL_ACCESS, False, self.pid)
                if not self.process_handle:
                    raise PermissionError(f"Access Denied to PID {self.pid}. Run as Administrator.")
                return self.pid
        raise ProcessLookupError(f"Process '{process_name}' is not currently running.")

    def _get_module_bounds(self, module_name: str) -> Tuple[int, int]:
        """Resolves memory space block boundary ranges for scanning."""
        try:
            process = psutil.Process(self.pid)
            if module_name.lower() in ["$process", self.process_name]:
                memory_info = process.memory_maps(grouped=False)
                if memory_info:
                    return int(memory_info.addr, 16), 0x20000000  # Default 512MB scan range
            
            for map_item in process.memory_maps(grouped=False):
                if module_name.lower() in map_item.path.lower():
                    base_addr = int(map_item.addr.split('-'), 16)
                    return base_addr, 0x10000000
        except Exception:
            pass
        return 0, 0

    def _aob_scan(self, module_name: str, pattern_str: str) -> Optional[int]:
        """Transforms wildcard inputs and scans target memory bounds."""
        base, scan_range = self._get_module_bounds(module_name)
        if base == 0:
            return None

        # Translate Cheat Engine '??' wildcards to regex patterns
        regex_pattern = b""
        for byte in pattern_str.split():
            if byte in ["??", "?", "x"]:
                regex_pattern += b"."
            else:
                regex_pattern += re.escape(bytes.fromhex(byte))

        compiled_regex = re.compile(regex_pattern)
        buffer = ctypes.create_string_buffer(0x1000000)  # Read 16MB space chunks
        bytes_read = ctypes.c_size_t(0)

        if KERNEL32.ReadProcessMemory(self.process_handle, base, buffer, len(buffer), ctypes.byref(bytes_read)):
            match = compiled_regex.search(buffer.raw[:bytes_read.value])
            if match:
                return base + match.start()
        return None

    def load_asat(self, file_path: pathlib.Path):
        """Parses and executes custom .asat script workflows."""
        with open(file_path, 'r') as f:
            content = f.read()

        lines = [line.strip() for line in content.splitlines() if line.strip()]
        iterator = iter(range(len(lines)))

        for i in iterator:
            line = lines[i]

            # Parse assignment command: pid=ntp("Game.exe")
            if "pid=ntp(" in line.replace(" ", ""):
                proc_name = re.search(r'ntp\("([^"]+)"\)', line).group(1)
                self.ntp(proc_name)
                console.print(f"[green][+][/green] Attached to process: [cyan]{proc_name}[/cyan] (PID: {self.pid})")
                continue

            # Parse standard AOB commands: aobscanmodule(symbol, module, pattern)
            aob_match = re.match(r"aobscanmodule\(([^,]+),([^,]+),([^)]+)\)", line, re.IGNORECASE)
            if aob_match:
                symbol, mod, pattern = aob_match.group(1).strip(), aob_match.group(2).strip(), aob_match.group(3).strip()
                address = self._aob_scan(mod, pattern)
                if address:
                    self.symbol_table[symbol] = address
                    console.print(f"[green][+][/green] Found AOB for [yellow]{symbol}[/yellow] at [magenta]{hex(address)}[/magenta]")
                else:
                    raise ValueError(f"Pattern matching failed for symbol: {symbol}")
                continue

            # Parse memory patch logic: symbol+offset:
            write_match = re.match(r"([A-Za-z0-9_$]+)\+?([0-9A-Fa-fXx]*):", line)
            if write_match:
                symbol = write_match.group(1).strip()
                offset_str = write_match.group(2).strip()

                if symbol in self.symbol_table and i + 1 < len(lines):
                    next_line = lines[i + 1]
                    if next_line.lower().startswith("db "):
                        hex_str = next_line[3:].replace(" ", "")
                        payload = bytes.fromhex(hex_str)
                        
                        # Calculate target memory address destination
                        offset = int(offset_str, 16) if offset_str else 0
                        target_address = self.symbol_table[symbol] + offset
                        
                        # Apply patches to the running target
                        written = ctypes.c_size_t(0)
                        success = KERNEL32.WriteProcessMemory(
                            self.process_handle, target_address, payload, len(payload), ctypes.byref(written)
                        )
                        if success:
                            console.print(f"[green][+][/green] Patched [cyan]{hex_str}[/cyan] into memory address [magenta]{hex(target_address)}[/magenta]")
                        next(iterator, None) # Skip reading payload row again


@app.callback(invoke_without_command=True)
def main(
    script: pathlib.Path = typer.Argument(..., help="The path to your .asat script file configuration")
) -> None:
    """Console script interface to load and inject memory scripts."""
    if not script.exists():
        console.print(f"[red]Error:[/red] Script file '{script}' could not be found.")
        raise typer.Exit(code=1)
        
    try:
        engine = AstroEngine()
        engine.load_asat(script)
        console.print("[bold green]Script injection routine finished successfully![/bold green]")
    except Exception as e:
        console.print(f"[bold red]Execution Failure:[/bold red] {e}")
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()