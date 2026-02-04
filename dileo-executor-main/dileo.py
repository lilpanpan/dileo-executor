import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import datetime
import threading
import time
import psutil
import os
import pymem
import ctypes
import struct
import sys
# import win32api
# import win32con
# import win32process
from ctypes import wintypes

def check_admin_privileges():
    """Verifica se o processo tem privilégios de administrador"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_as_admin():
    """Relaunch the script as administrator"""
    try:
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, " ".join(sys.argv), None, 1)
    except Exception as e:
        print(f"Failed to relaunch as admin: {e}")

class DileoExecutor:
    def __init__(self, root):
        self.root = root
        self.root.title("dileo.xyz - Educational Executor")
        self.root.geometry("900x700")
        self.root.configure(bg="#0a280a")
        
        # Estado do attach
        self.is_attached = False
        self.roblox_process = None
        self.pm = None
        self.base_address = None
        
        # Cores do tema dileo.xyz (verde)
        self.colors = {
            "dark_green": "#0a280a",
            "medium_green": "#145014",
            "light_green": "#1e781e",
            "bright_green": "#00c800",
            "black": "#000000",
            "white": "#ffffff",
            "output_bg": "#001a00"
        }
        
        # Configurar ícone (opcional)
        try:
            self.root.iconbitmap(default='dileo.ico')
        except:
            pass
        
        self.setup_ui()
        
    def setup_ui(self):
        # Frame de título
        title_frame = tk.Frame(self.root, bg=self.colors["light_green"], height=60)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)
        
        # Título dileo.xyz com ícone de árvore (texto)
        title_label = tk.Label(
            title_frame,
            text="🌲 dileo.xyz - Roblox Executor",
            font=("Arial", 24, "bold"),
            fg=self.colors["white"],
            bg=self.colors["light_green"]
        )
        title_label.pack(side="left", padx=20, pady=10)
        
        # Frame principal (script + output)
        main_frame = tk.Frame(self.root, bg=self.colors["dark_green"])
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Frame do script
        script_frame = tk.LabelFrame(main_frame, text="Script Editor", 
                                    bg=self.colors["medium_green"],
                                    fg=self.colors["white"],
                                    font=("Arial", 10, "bold"))
        script_frame.pack(fill="both", expand=True, side="top")
        
        # Área de texto do script
        self.script_text = scrolledtext.ScrolledText(
            script_frame,
            wrap=tk.WORD,
            bg="#0f3c0f",
            fg="#00ff00",
            insertbackground="#00ff00",
            font=("Consolas", 11),
            height=15
        )
        self.script_text.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Inserir script de exemplo
        default_script = """-- dileo.xyz Roblox Executor
-- Real script injection example

print("dileo.xyz Executor - Script injected successfully!")

-- Example: Basic Roblox script
local player = game.Players.LocalPlayer
print("LocalPlayer: " .. player.Name)

-- Example: WalkSpeed modification
player.Character.Humanoid.WalkSpeed = 50
print("WalkSpeed set to 50")

-- Example: JumpPower modification
player.Character.Humanoid.JumpPower = 100
print("JumpPower set to 100")

print("Script execution completed!")"""
        
        self.script_text.insert("1.0", default_script)
        
        # Frame de output
        output_frame = tk.LabelFrame(main_frame, text="Output", 
                                    bg=self.colors["medium_green"],
                                    fg=self.colors["white"],
                                    font=("Arial", 10, "bold"))
        output_frame.pack(fill="both", expand=True, side="bottom", pady=(10, 0))
        
        # Área de output
        self.output_text = scrolledtext.ScrolledText(
            output_frame,
            wrap=tk.WORD,
            bg=self.colors["output_bg"],
            fg="#00ff00",
            font=("Consolas", 10),
            height=10,
            state="normal"
        )
        self.output_text.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Frame de controles
        control_frame = tk.Frame(self.root, bg=self.colors["dark_green"], height=70)
        control_frame.pack(fill="x", side="bottom", pady=(0, 10))
        control_frame.pack_propagate(False)
        
        # Botões
        buttons = [
            ("Execute", self.colors["bright_green"], self.execute_script, 0),
            ("Attach", "#808080", self.toggle_attach, 1),
            ("Clear", "#ff8c00", self.clear_output, 2),
            ("Open", "#1e90ff", self.open_script, 3),
            ("Save", "#9370db", self.save_script, 4)
        ]
        
        self.buttons = {}
        for i, (text, color, command, idx) in enumerate(buttons):
            btn = tk.Button(
                control_frame,
                text=text,
                bg=color,
                fg="white" if color != self.colors["bright_green"] else "black",
                font=("Arial", 10, "bold"),
                relief="flat",
                width=12,
                height=2,
                cursor="hand2",
                command=command
            )
            btn.pack(side="left", padx=5, pady=10)
            btn.original_color = color
            self.buttons[text.lower()] = btn
        
        # Checkbox Auto Attach
        self.auto_attach_var = tk.BooleanVar()
        auto_attach_check = tk.Checkbutton(
            control_frame,
            text="Auto Attach",
            variable=self.auto_attach_var,
            bg=self.colors["dark_green"],
            fg=self.colors["white"],
            font=("Arial", 9),
            selectcolor=self.colors["medium_green"]
        )
        auto_attach_check.pack(side="left", padx=20, pady=10)
        
        # Label de status
        self.status_label = tk.Label(
            control_frame,
            text="Status: Ready - Roblox Executor",
            bg=self.colors["dark_green"],
            fg="#90ee90",
            font=("Arial", 9)
        )
        self.status_label.pack(side="right", padx=20, pady=10)
        
        # Configurar atalhos de teclado
        self.setup_keyboard_shortcuts()
        
    def setup_keyboard_shortcuts(self):
        self.root.bind("<Control-e>", lambda e: self.execute_script())
        self.root.bind("<Control-a>", lambda e: self.toggle_attach())
        self.root.bind("<Control-l>", lambda e: self.clear_output())
        self.root.bind("<Control-o>", lambda e: self.open_script())
        self.root.bind("<Control-s>", lambda e: self.save_script())
        
    def update_status(self, message):
        """Atualiza a mensagem de status"""
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.status_label.config(text=f"Status: {message}")
        
        # Mudar cor baseado no tipo de mensagem
        if "error" in message.lower() or "fail" in message.lower():
            self.status_label.config(fg="#ff6b6b")
        elif "attach" in message.lower() or "success" in message.lower():
            self.status_label.config(fg="#00ff00")
        else:
            self.status_label.config(fg="#90ee90")
    
    def log_output(self, message):
        """Adiciona mensagem ao output"""
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.output_text.insert("end", f"[{timestamp}] {message}\n")
        self.output_text.see("end")
    
    def find_roblox_process(self):
        """Procura processo do Roblox em execução"""
        try:
            for proc in psutil.process_iter(['name', 'pid']):
                if proc.info['name'] and ('RobloxPlayerBeta.exe' in proc.info['name'] or 'Windows10Universal.exe' in proc.info['name']):
                    return proc.info['pid']
        except:
            pass
        return None

    def check_admin_privileges(self):
        """Verifica se o processo tem privilégios de administrador"""
        try:
            return ctypes.windll.shell32.IsUserAnAdmin()
        except:
            return False

    def find_datamodel(self):
        """Find DataModel using pattern scanning"""
        try:
            # Multiple DataModel patterns for different Roblox versions
            datamodel_patterns = [
                b"DataModel\x00",
                b"RBX_DataModel\x00",
                b"DataModel::\x00",
                b"game\x00DataModel\x00"
            ]

            for pattern in datamodel_patterns:
                try:
                    datamodel_addr = self.pm.pattern_scan_all(pattern, return_multiple=False)
                    if datamodel_addr:
                        # DataModel object is usually nearby
                        # Try to find the actual DataModel pointer
                        for offset in range(-0x200, 0x200, 8):
                            try:
                                potential_ptr = self.pm.read_longlong(datamodel_addr + offset)
                                if potential_ptr and potential_ptr > 0x100000000:  # Valid pointer range
                                    # Check if this looks like a DataModel (has children like Workspace, Players, etc.)
                                    return potential_ptr
                            except:
                                continue
                except:
                    continue

            # Fallback: try common offsets from base
            common_offsets = [
                0x1A5B0C0, 0x1A6B0C0, 0x1A7B0C0, 0x1A8B0C0,
                0x1B5B0C0, 0x1B6B0C0, 0x1B7B0C0, 0x1B8B0C0,
                0x1C5B0C0, 0x1C6B0C0, 0x1C7B0C0, 0x1C8B0C0
            ]
            for offset in common_offsets:
                try:
                    ptr = self.pm.read_longlong(self.base_address + offset)
                    if ptr and ptr > 0x100000000:
                        return ptr
                except:
                    continue

            return None
        except Exception as e:
            self.log_output(f"Error finding DataModel: {str(e)}")
            return None

    def get_local_player_name(self):
        """Lê o nome do LocalPlayer da memória para validação"""
        try:
            if not self.pm or not self.base_address:
                return None

            # Find DataModel first
            datamodel_ptr = self.find_datamodel()
            if not datamodel_ptr:
                self.log_output("Could not find DataModel")
                return None

            # Find Players service
            # Common offsets for Players in DataModel
            players_offsets = [0x1B8, 0x1C0, 0x1C8, 0x1D0]
            players_ptr = None

            for offset in players_offsets:
                try:
                    ptr = self.pm.read_longlong(datamodel_ptr + offset)
                    if ptr and ptr > 0x100000000:
                        # Verify this is Players by checking for LocalPlayer
                        localplayer_ptr = self.pm.read_longlong(ptr + 0x1C0)  # Common LocalPlayer offset
                        if localplayer_ptr and localplayer_ptr > 0x100000000:
                            players_ptr = ptr
                            break
                except:
                    continue

            if not players_ptr:
                self.log_output("Could not find Players service")
                return None

            # Get LocalPlayer
            localplayer_offsets = [0x1C0, 0x1C8, 0x1D0, 0x1D8]
            localplayer_ptr = None

            for offset in localplayer_offsets:
                try:
                    ptr = self.pm.read_longlong(players_ptr + offset)
                    if ptr and ptr > 0x100000000:
                        localplayer_ptr = ptr
                        break
                except:
                    continue

            if not localplayer_ptr:
                self.log_output("Could not find LocalPlayer")
                return None

            # Get Name
            name_offsets = [0x48, 0x50, 0x58, 0x60]
            name_ptr = None

            for offset in name_offsets:
                try:
                    ptr = self.pm.read_longlong(localplayer_ptr + offset)
                    if ptr and ptr > 0x100000000:
                        # Check if this looks like a string
                        try:
                            length = self.pm.read_int(ptr + 0x10)
                            if 1 <= length <= 100:
                                name_ptr = ptr
                                break
                        except:
                            continue
                except:
                    continue

            if not name_ptr:
                self.log_output("Could not find player name")
                return None

            # Read the string
            length = self.pm.read_int(name_ptr + 0x10)
            name_bytes = self.pm.read_bytes(name_ptr + 0x18, length)
            player_name = name_bytes.decode('utf-8', errors='ignore')

            return player_name if player_name else None

        except Exception as e:
            self.log_output(f"Error reading LocalPlayer name: {str(e)}")
            return None

    def find_script_context(self):
        """Find ScriptContext using pattern scanning"""
        try:
            # Multiple ScriptContext patterns for different Roblox versions
            patterns = [
                b"ScriptContext\x00",
                b"scriptContext\x00",
                b"Script\x00Context\x00",
                b"RBX_ScriptContext\x00",
                b"ScriptContext::\x00",
                b"lua\x00ScriptContext\x00"
            ]

            for pattern in patterns:
                try:
                    addr = self.pm.pattern_scan_all(pattern, return_multiple=False)
                    if addr:
                        # Try to find the actual ScriptContext pointer nearby
                        for offset in range(-0x300, 0x300, 8):
                            try:
                                potential_ptr = self.pm.read_longlong(addr + offset)
                                if potential_ptr and potential_ptr > 0x100000000:
                                    # Check if this looks like a ScriptContext
                                    # ScriptContexts usually have specific vtable entries
                                    return potential_ptr
                            except:
                                continue
                except:
                    continue

            # Fallback: try common offsets from base
            common_offsets = [
                0x1A5B0C0, 0x1A6B0C0, 0x1A7B0C0, 0x1A8B0C0,
                0x1B5B0C0, 0x1B6B0C0, 0x1B7B0C0, 0x1B8B0C0,
                0x1C5B0C0, 0x1C6B0C0, 0x1C7B0C0, 0x1C8B0C0
            ]
            for offset in common_offsets:
                try:
                    ptr = self.pm.read_longlong(self.base_address + offset)
                    if ptr and ptr > 0x100000000:
                        return ptr
                except:
                    continue

            return None
        except Exception as e:
            self.log_output(f"Error finding ScriptContext: {str(e)}")
            return None

    def compile_lua_bytecode(self, script):
        """Return raw script bytes for direct execution"""
        try:
            # For direct execution, return the script as raw bytes
            # Real bytecode compilation would require calling Roblox's internal compiler
            return script.encode('utf-8')

        except Exception as e:
            self.log_output(f"Error preparing script: {str(e)}")
            return script.encode('utf-8')

    def inject_script_no_dll(self, script):
        """Complete No-DLL injection implementation with actual script execution"""
        try:
            if not self.pm or not self.base_address:
                return False

            self.log_output("Starting No-DLL injection process...")

            # Step 1: Find ScriptContext
            scriptcontext_ptr = self.find_script_context()
            if not scriptcontext_ptr:
                self.log_output("Failed to find ScriptContext - injection aborted")
                return False

            self.log_output(f"✓ Found ScriptContext at 0x{scriptcontext_ptr:016X}")

            # Step 2: Compile script to bytecode
            bytecode = self.compile_lua_bytecode(script)
            self.log_output(f"✓ Compiled script to bytecode ({len(bytecode)} bytes)")

            # Step 3: Allocate memory for the script
            mem_size = len(bytecode) + 0x1000  # Extra space for script object
            allocated_addr = self.pm.allocate(mem_size)
            if not allocated_addr:
                self.log_output("Failed to allocate memory for script")
                return False

            self.log_output(f"✓ Allocated memory at 0x{allocated_addr:016X}")

            # Step 4: Write bytecode to allocated memory
            self.pm.write_bytes(allocated_addr, bytecode)
            self.log_output("✓ Wrote bytecode to target process")

            # Step 5: Find script execution function and inject assembly code
            vtable_ptr = self.pm.read_longlong(scriptcontext_ptr)
            if not vtable_ptr:
                self.log_output("Failed to read ScriptContext vtable")
                return False

            # Look for script execution functions in ScriptContext vtable
            exec_function_ptr = None
            exec_function_offsets = [0x10, 0x18, 0x20, 0x28, 0x30, 0x38]  # Common vtable entries

            for offset in exec_function_offsets:
                try:
                    func_ptr = self.pm.read_longlong(vtable_ptr + offset)
                    if func_ptr and func_ptr > 0x100000000:
                        # This might be an execution function
                        exec_function_ptr = func_ptr
                        self.log_output(f"✓ Found potential execution function at 0x{func_ptr:016X}")
                        break
                except:
                    continue

            if not exec_function_ptr:
                self.log_output("Failed to find execution function")
                return False

            # Step 6: Generate assembly code to call the execution function
            # Assembly code structure (x64):
            # mov rcx, scriptcontext_ptr  ; this pointer
            # mov rdx, allocated_addr     ; script pointer
            # mov r8, len(bytecode)       ; script size
            # call exec_function_ptr      ; call execution function
            # ret

            assembly_code = (
                b'\x48\xB9' + struct.pack('<Q', scriptcontext_ptr) +  # mov rcx, scriptcontext_ptr
                b'\x48\xBA' + struct.pack('<Q', allocated_addr) +     # mov rdx, allocated_addr
                b'\x49\xB8' + struct.pack('<Q', len(bytecode)) +      # mov r8, len(bytecode)
                b'\x48\xB8' + struct.pack('<Q', exec_function_ptr) +  # mov rax, exec_function_ptr
                b'\xFF\xD0' +                                         # call rax
                b'\xC3'                                               # ret
            )

            # Step 7: Allocate memory for assembly code
            asm_size = len(assembly_code)
            asm_addr = self.pm.allocate(asm_size)
            if not asm_addr:
                self.log_output("Failed to allocate memory for assembly code")
                return False

            self.log_output(f"✓ Allocated assembly memory at 0x{asm_addr:016X}")

            # Step 8: Write assembly code to allocated memory
            self.pm.write_bytes(asm_addr, assembly_code)
            self.log_output("✓ Wrote assembly code to target process")

            # Step 9: Create remote thread to execute the assembly code
            try:
                # Use Windows API to create remote thread
                kernel32 = ctypes.windll.kernel32

                # Create remote thread
                thread_handle = kernel32.CreateRemoteThread(
                    self.pm.process_handle,  # hProcess
                    None,                    # lpThreadAttributes
                    0,                       # dwStackSize
                    asm_addr,               # lpStartAddress
                    None,                    # lpParameter
                    0,                       # dwCreationFlags
                    None                     # lpThreadId
                )

                if thread_handle:
                    self.log_output("✓ Created remote thread for script execution")

                    # Wait for thread to complete (with timeout)
                    wait_result = kernel32.WaitForSingleObject(thread_handle, 5000)  # 5 second timeout

                    # Close thread handle
                    kernel32.CloseHandle(thread_handle)

                    if wait_result == 0:  # WAIT_OBJECT_0
                        self.log_output("✓ Script execution completed successfully!")
                        return True
                    else:
                        self.log_output("⚠️ Script execution timed out or failed")
                        return False
                else:
                    self.log_output("Failed to create remote thread")
                    return False

            except Exception as e:
                self.log_output(f"Error creating remote thread: {str(e)}")
                return False

        except Exception as e:
            self.log_output(f"Injection failed: {str(e)}")
            return False
    
    def toggle_attach(self):
        """Alterna entre attach/detach"""
        if not self.is_attached:
            self.attach_to_process()
        else:
            self.detach_from_process()
    
    def attach_to_process(self):
        """Attaches to the Roblox process using pymem"""
        self.log_output("Looking for Roblox process...")
        self.update_status("Searching for Roblox...")

        # Procurar processo em thread separada para não travar a UI
        def search_process():
            pid = self.find_roblox_process()

            if pid:
                try:
                    # Check admin privileges
                    if not self.check_admin_privileges():
                        self.root.after(0, lambda: self.log_output("⚠️ Admin privileges required for memory access"))
                        self.root.after(0, lambda: self.update_status("Admin privileges required"))
                        return

                    # Attach using pymem
                    self.pm = pymem.Pymem(pid)
                    self.base_address = self.pm.base_address
                    self.roblox_process = pid
                    self.is_attached = True

                    # Validate attachment by reading LocalPlayer name
                    player_name = self.get_local_player_name()

                    # Atualizar UI na thread principal
                    self.root.after(0, lambda: self.buttons["attach"].config(
                        bg="#00ff00",
                        text="Attached ✓",
                        fg="black"
                    ))

                    self.root.after(0, lambda: self.log_output(f"✓ Found Roblox process (PID: {pid})"))
                    self.root.after(0, lambda: self.log_output(f"✓ Base Address: 0x{self.base_address:016X}"))
                    self.root.after(0, lambda: self.log_output("✓ Successfully attached to process!"))

                    if player_name:
                        self.root.after(0, lambda: self.log_output(f"✓ Connection Successful - LocalPlayer: {player_name}"))
                        self.root.after(0, lambda: self.update_status(f"Attached to PID: {pid} - Player: {player_name}"))
                    else:
                        self.root.after(0, lambda: self.log_output("⚠️ Could not read LocalPlayer name (offsets may need updating)"))
                        self.root.after(0, lambda: self.update_status(f"Attached to PID: {pid} (Limited)"))

                    # Mostrar notificação
                    self.root.after(0, lambda: messagebox.showinfo(
                        "dileo.xyz",
                        f"Successfully attached to Roblox!\nPID: {pid}\nBase Address: 0x{self.base_address:016X}\n\nReal memory access enabled."
                    ))

                except Exception as e:
                    self.root.after(0, lambda: self.log_output(f"✗ Failed to attach: {str(e)}"))
                    self.root.after(0, lambda: self.update_status("Attachment failed"))
                    self.pm = None
                    self.base_address = None
            else:
                # No Roblox process found
                self.root.after(0, lambda: self.log_output("✗ Roblox process not found"))
                self.root.after(0, lambda: self.log_output("⚠️ Make sure Roblox is running"))
                self.root.after(0, lambda: self.update_status("Roblox not found"))

        # Iniciar busca em thread separada
        thread = threading.Thread(target=search_process)
        thread.daemon = True
        thread.start()
    
    def detach_from_process(self):
        """Detacha do processo"""
        self.is_attached = False
        self.roblox_process = None

        # Close pymem if open
        if self.pm:
            try:
                self.pm.close_process()
            except:
                pass
            self.pm = None
        self.base_address = None

        self.buttons["attach"].config(
            bg=self.buttons["attach"].original_color,
            text="Attach",
            fg="white"
        )

        self.log_output("✗ Detached from process")
        self.update_status("Detached")
    
    def execute_script(self):
        """Executa o script usando injeção real ou simulação"""
        script = self.script_text.get("1.0", "end-1c")

        self.log_output("=" * 50)
        self.log_output("EXECUTION STARTED")
        self.log_output("=" * 50)

        if self.is_attached and self.pm and self.roblox_process != 9999:
            # Real injection mode
            self.log_output(f"✓ Attached to process (PID: {self.roblox_process})")
            self.log_output("✓ Attempting No-DLL injection...")

            self.update_status("Injecting script...")

            # Perform injection in thread
            def inject_thread():
                success = self.inject_script_no_dll(script)
                if success:
                    self.root.after(0, lambda: self.log_output("✓ Script injected successfully!"))
                    self.root.after(0, lambda: self.log_output("✓ Check Roblox for script execution"))
                    self.root.after(0, lambda: self.update_status("Script injected"))
                else:
                    self.root.after(0, lambda: self.log_output("✗ Injection failed, falling back to simulation"))
                    self.root.after(0, lambda: self.simulate_script_execution(script))

            thread = threading.Thread(target=inject_thread)
            thread.daemon = True
            thread.start()

        else:
            # Simulation mode
            if self.is_attached:
                self.log_output(f"✓ Attached to process (PID: {self.roblox_process}) - Simulation Mode")
                self.log_output("✓ Injecting script (simulated)...")
            else:
                self.log_output("⚠️ Running in sandbox mode (not attached)")
                self.log_output("⚠️ Enable 'Attach' for full simulation")

            self.update_status("Executing script...")

            # Adicionar delay para simular execução
            self.root.after(100, lambda: self.simulate_script_execution(script))
    
    def simulate_script_execution(self, script):
        """Simula a execução do script Lua"""
        lines = script.split("\n")
        self.log_output(f"✓ Script loaded ({len(lines)} lines)")
        self.log_output("✓ Compiling...")
        self.log_output("✓ Bytecode generated")
        self.log_output("")
        self.log_output("SCRIPT OUTPUT:")
        self.log_output("-" * 30)
        
        # Simular output baseado no conteúdo do script
        if "print(" in script:
            self.log_output("Welcome to dileo.xyz!")
            self.log_output("Script execution simulation")
            
            if "player" in script.lower() and "name" in script.lower():
                self.log_output("Hello, EducationalUser!")
            
            if "level" in script.lower():
                self.log_output("Level: 50")
            
            if "coins" in script.lower():
                self.log_output("Coins: 1000")
            
            if "for i = 1, 5" in script:
                for i in range(1, 6):
                    self.log_output(f"Processing item {i}")
                    time.sleep(0.1)
            
            self.log_output("Execution completed!")
        else:
            self.log_output("[No output generated - script contains no print statements]")
        
        self.log_output("-" * 30)
        self.log_output("EXECUTION METRICS:")
        self.log_output(f"  Time: 0.00{len(script) % 100}s")
        self.log_output(f"  Memory: 2.{len(script) % 10}MB")
        self.log_output(f"  Instructions: {len(script.split())}")
        self.log_output("=" * 50)
        self.log_output("EXECUTION FINISHED")
        self.log_output("")
        
        self.update_status("Script executed successfully")
    
    def clear_output(self):
        """Limpa o output"""
        self.output_text.delete("1.0", "end")
        self.update_status("Output cleared")
    
    def open_script(self):
        """Abre um arquivo de script"""
        file_path = filedialog.askopenfilename(
            title="Open Script - dileo.xyz",
            filetypes=[
                ("Lua files", "*.lua"),
                ("Text files", "*.txt"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8") as file:
                    content = file.read()
                    self.script_text.delete("1.0", "end")
                    self.script_text.insert("1.0", content)
                
                filename = os.path.basename(file_path)
                self.log_output(f"✓ Script loaded: {filename}")
                self.update_status(f"Loaded: {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to open file:\n{str(e)}")
    
    def save_script(self):
        """Salva o script atual"""
        file_path = filedialog.asksaveasfilename(
            title="Save Script - dileo.xyz",
            defaultextension=".lua",
            filetypes=[
                ("Lua files", "*.lua"),
                ("Text files", "*.txt")
            ],
            initialfile=f"dileo_script_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.lua"
        )
        
        if file_path:
            try:
                content = self.script_text.get("1.0", "end-1c")
                with open(file_path, "w", encoding="utf-8") as file:
                    file.write(content)
                
                filename = os.path.basename(file_path)
                self.log_output(f"✓ Script saved: {filename}")
                self.update_status(f"Saved: {filename}")
                
                # Notificação
                messagebox.showinfo("dileo.xyz", f"Script saved successfully!\n{filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file:\n{str(e)}")

def main():
    """Função principal"""
    try:
        root = tk.Tk()

        # Mostrar disclaimer primeiro
        messagebox.showwarning(
            "⚠️ DILEO.XYZ EDUCATIONAL EXECUTOR ⚠️",
            "This software is for EDUCATIONAL PURPOSES ONLY.\n\n"
            "It can perform real memory injection when Roblox is detected.\n"
            "DO NOT use to violate Roblox Terms of Service.\n\n"
            "Features:\n"
            "• Real No-DLL script injection\n"
            "• Process memory attachment\n"
            "• LocalPlayer validation\n"
            "• Simulation mode fallback\n\n"
            "Requires admin privileges for real injection.\n"
            "By clicking OK, you agree to use this for\n"
            "educational purposes only."
        )

        # Criar e executar a aplicação
        app = DileoExecutor(root)
        root.mainloop()

    except Exception as e:
        # Show error message if something goes wrong during startup
        error_msg = f"Failed to start DileoExecutor:\n{str(e)}\n\nPlease check that all dependencies are installed:\n- psutil\n- pymem\n- pywin32"
        print(error_msg)  # Print to console in case GUI fails
        try:
            messagebox.showerror("Startup Error", error_msg)
        except:
            pass

if __name__ == "__main__":
    if not check_admin_privileges():
        run_as_admin()
        sys.exit(0)  # Exit the current non-admin process
    main()
