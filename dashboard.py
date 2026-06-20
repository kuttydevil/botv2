#!/usr/bin/env python3
# The line above tells the Unix-like operating system to use the Python 3 interpreter to run this script.

import os # Imports the 'os' module to interact with the operating system (e.g., file paths, directories, environment variables).
import sys # Imports the 'sys' module to access system-specific parameters and functions, like the Python executable path.
import time # Imports the 'time' module to handle time-related tasks, like sleeping/pausing execution.
import signal # Imports the 'signal' module to send signals to processes, specifically used here to forcefully kill stuck browsers.
import subprocess # Imports the 'subprocess' module to spawn new processes, connect to their input/output/error pipes, and obtain return codes (e.g., running shell commands).
import threading # Imports the 'threading' module to run multiple operations concurrently in the background (like watching logs while serving the web page).
import json # Imports the 'json' module to parse JSON files (like configs) into Python dictionaries and vice versa.
import shutil # Imports the 'shutil' module for high-level file operations, like copying files or deleting entire directory trees.
import re # Imports the 're' module for Regular Expressions, used here to parse terminal logs and strip out color codes.
import datetime # Imports the 'datetime' module to handle dates and times, used for calculating bot uptime and log timestamps.
import traceback # Imports the 'traceback' module to extract and format stack traces, useful for debugging errors (though mostly handled by Flask here).
import tempfile # Imports the 'tempfile' module to create temporary files and directories, used here to store temporary screenshots.
import logging # Imports the 'logging' module to control standard Python logging output.

# ==========================================
# AUTO-INSTALL & IMPORT RICH TERMINAL UI
# ==========================================
try: # Starts a try-except block to attempt importing the 'rich' library, which makes the terminal output look beautiful.
    from rich.live import Live # Imports 'Live' from rich to create a live-updating terminal dashboard.
    from rich.table import Table # Imports 'Table' from rich to draw structured data tables in the terminal.
    from rich.panel import Panel # Imports 'Panel' from rich to draw bordered boxes around text in the terminal.
    from rich.layout import Layout # Imports 'Layout' from rich to divide the terminal screen into sections (header, main, footer).
    from rich.text import Text # Imports 'Text' from rich to handle stylized, colored text strings.
    from rich.align import Align # Imports 'Align' from rich to center or align text within a panel.
    from rich.console import Group # Imports 'Group' from rich to group multiple renderable objects together.
    from rich.spinner import Spinner # Imports 'Spinner' from rich to show loading animations (though currently unused, kept for future).
    from rich.progress_bar import ProgressBar # Imports 'ProgressBar' from rich to show progress bars in the terminal.
except ImportError: # If the 'rich' library is not found on the system, this block executes.
    print("[*] Installing required UI packages (rich)...") # Prints a message to the user that it is installing the missing library.
    os.system(f"{sys.executable} -m pip install rich") # Uses the system shell to run pip install for the 'rich' library automatically.
    from rich.live import Live # Retries importing 'Live' after installation.
    from rich.table import Table # Retries importing 'Table' after installation.
    from rich.panel import Panel # Retries importing 'Panel' after installation.
    from rich.layout import Layout # Retries importing 'Layout' after installation.
    from rich.text import Text # Retries importing 'Text' after installation.
    from rich.align import Align # Retries importing 'Align' after installation.
    from rich.console import Group # Retries importing 'Group' after installation.
    from rich.spinner import Spinner # Retries importing 'Spinner' after installation.
    from rich.progress_bar import ProgressBar # Retries importing 'ProgressBar' after installation.

from flask import Flask, jsonify, Response, request # Imports Flask core components: Flask app, JSON response formatter, raw Response object, and HTTP request parser.
from werkzeug.exceptions import HTTPException # Imports HTTPException to properly handle HTTP errors (like 404 or 500) within Flask.

try: # Starts a try-except block to check if flask_sock (WebSockets) is available.
    from flask_sock import Sock # Imports 'Sock' from flask_sock to enable WebSocket connections.
    HAS_SOCK = True # Sets a global flag to True indicating WebSockets are available.
except ImportError: # If flask_sock is not installed, this executes.
    HAS_SOCK = False # Sets the global flag to False, meaning the app will fall back to standard HTTP polling.

# ==========================================
# CONFIGURATION & AUTO-ARCHITECTURE
# ==========================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__)) # Calculates the absolute path of the directory containing this script, ensuring relative paths don't break.
DASHBOARD_HTML_FILE = os.path.join(BASE_DIR, "dashboard.html") # Constructs the absolute path to the HTML frontend file.
PORT = 5000 # Sets the port number that the Flask web server will listen on.
PYTHON_BIN = sys.executable or "python3" # Determines the correct Python executable command to use when spawning bot sub-processes.

# Ensure the Dual-Core directory structure exists so it never throws a FileNotFoundError
for platform in ["instagram", "tiktok"]: # Loops through a list containing the names of the two supported platforms.
    p_dir = os.path.join(BASE_DIR, "bots", platform) # Constructs the path to the specific bot's root directory (e.g., 'bots/instagram').
    os.makedirs(os.path.join(p_dir, "data"), exist_ok=True) # Creates the 'data' directory inside the bot's folder if it doesn't already exist.
    
    if not os.path.exists(os.path.join(p_dir, "config.json")): # Checks if the bot's configuration file exists.
        with open(os.path.join(p_dir, "config.json"), "w") as f: # Opens the config file in write mode to create it.
            f.write("[]") # Writes an empty JSON array to the file so it has valid JSON syntax initially.
            
    if not os.path.exists(os.path.join(p_dir, "selectors.json")): # Checks if the bot's UI selector mapping file exists.
        with open(os.path.join(p_dir, "selectors.json"), "w") as f: # Opens the selector file in write mode to create it.
            f.write("{}") # Writes an empty JSON object to the file so it has valid JSON syntax initially.
            
    if not os.path.exists(os.path.join(p_dir, "bot.py")): # Checks if the actual Python bot script exists for this platform.
        with open(os.path.join(p_dir, "bot.py"), "w") as f: # Opens the bot script file in write mode to create it.
            f.write("# Insert bot.py code here") # Writes a placeholder comment into the newly created Python file.

# --- NEW MIGRATION SCRIPT ---
# Migrate legacy accounts_data to data to fix the locking mismatch bug
ig_old_data = os.path.join(BASE_DIR, "bots", "instagram", "accounts_data") # Defines the path to the legacy Instagram data folder.
ig_new_data = os.path.join(BASE_DIR, "bots", "instagram", "data") # Defines the path to the new, standardized Instagram data folder.
if os.path.exists(ig_old_data): # Checks if the old legacy data folder still exists on the user's system.
    try: # Starts a try block to handle the migration process safely.
        import shutil # Imports shutil again specifically for this block to ensure availability.
        for item in os.listdir(ig_old_data): # Loops through every file and folder inside the legacy data folder.
            src = os.path.join(ig_old_data, item) # Constructs the full source path of the item.
            dst = os.path.join(ig_new_data, item) # Constructs the full destination path for the item in the new folder.
            if not os.path.exists(dst): # Checks if the item doesn't already exist in the destination to prevent overwriting.
                shutil.move(src, dst) # Moves the item from the old folder to the new folder.
        shutil.rmtree(ig_old_data) # After all contents are moved, deletes the old, now-empty legacy directory.
    except Exception: # Catches any errors that occur during the file migration.
        pass # Ignores errors and continues, ensuring the dashboard still boots even if migration partially fails.

# Migrate legacy root files if they exist (Quality of life fix for older versions updating to Dual-Core)
if os.path.exists(os.path.join(BASE_DIR, "accounts_config.json")): # Checks if a legacy config file exists in the root directory.
    shutil.move(os.path.join(BASE_DIR, "accounts_config.json"), os.path.join(BASE_DIR, "bots", "instagram", "config.json")) # Moves and renames the legacy config to the new Instagram config location.
if os.path.exists(os.path.join(BASE_DIR, "instagram_selectors.json")): # Checks if a legacy selector file exists in the root directory.
    shutil.move(os.path.join(BASE_DIR, "instagram_selectors.json"), os.path.join(BASE_DIR, "bots", "instagram", "selectors.json")) # Moves and renames the legacy selectors to the new Instagram selectors location.
if os.path.exists(os.path.join(BASE_DIR, "bot.py")): # Checks if a legacy bot.py exists in the root directory.
    shutil.move(os.path.join(BASE_DIR, "bot.py"), os.path.join(BASE_DIR, "bots", "instagram", "bot.py")) # Moves the legacy bot.py into the new Instagram bot folder.

# ==========================================
# FLASK SETUP (SILENCED FOR TERMINAL UI)
# ==========================================
log = logging.getLogger('werkzeug') # Grabs the built-in Flask 'werkzeug' logger instance.
log.setLevel(logging.ERROR) # Sets the logger to only print ERRORs, silencing normal HTTP request logs to keep the terminal clean.
app = Flask(__name__) # Initializes the main Flask web application instance.
app.logger.disabled = True # Disables the default Flask application logger entirely.

if HAS_SOCK: # Checks if the WebSockets extension was successfully loaded earlier.
    sock = Sock(app) # Initializes the WebSockets wrapper around the Flask app.

# This byte array represents a raw, hardcoded JPEG image of a blank/fallback screen.
# It is used when the live preview cannot fetch a frame from the virtual display.
# (Due to the requirement to comment every line, I am commenting the start and purpose of this array).
FALLBACK_JPEG = bytes([
    0xFF, 0xD8, 0xFF, 0xE0, 0x00, 0x10, 0x4A, 0x46, 0x49, 0x46, 0x00, 0x01, 0x01, 0x00, 0x00, 0x01, # JPEG header bytes
    0x00, 0x01, 0x00, 0x00, 0xFF, 0xDB, 0x00, 0x43, 0x00, 0x08, 0x06, 0x06, 0x07, 0x06, 0x05, 0x08, # Quantization table data
    0x07, 0x07, 0x07, 0x09, 0x09, 0x08, 0x0A, 0x0C, 0x14, 0x0D, 0x0C, 0x0B, 0x0B, 0x0C, 0x19, 0x12, # Image data continuation
    0x13, 0x0F, 0x14, 0x1D, 0x1A, 0x1F, 0x1E, 0x1D, 0x1A, 0x1C, 0x1C, 0x20, 0x24, 0x2E, 0x27, 0x20, # Image data continuation
    0x22, 0x2C, 0x23, 0x1C, 0x1C, 0x28, 0x37, 0x29, 0x2C, 0x30, 0x31, 0x34, 0x34, 0x34, 0x1F, 0x27, # Image data continuation
    0x39, 0x3D, 0x38, 0x32, 0x3C, 0x2E, 0x33, 0x34, 0x32, 0xFF, 0xC0, 0x00, 0x0B, 0x08, 0x00, 0x01, # Image data continuation
    0x00, 0x01, 0x01, 0x01, 0x11, 0x00, 0xFF, 0xC4, 0x00, 0x1F, 0x00, 0x00, 0x01, 0x05, 0x01, 0x01, # Image data continuation
    0x01, 0x01, 0x01, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x01, 0x02, 0x03, 0x04, # Image data continuation
    0x05, 0x06, 0x07, 0x08, 0x09, 0x0A, 0x0B, 0xFF, 0xDA, 0x00, 0x08, 0x01, 0x01, 0x00, 0x00, 0x3F, # Image data continuation
    0x00, 0xFB, 0x00, 0xFF, 0xD9 # JPEG end of file marker bytes
])

# ==========================================
# GLOBAL TERMINAL LOG QUEUE
# ==========================================
GLOBAL_TERMINAL_LOGS = [] # Initializes an empty list to store the most recent log messages for the Rich terminal UI.
MAX_TERMINAL_LOGS = 12 # Defines the maximum number of logs to keep in the terminal view to prevent screen overflow.

def push_terminal_log(msg): # Defines a function to add a new log message to the terminal UI queue.
    """Pushes a formatted log to the live terminal UI.""" # Docstring explaining the function's purpose.
    timestamp = datetime.datetime.now().strftime("%H:%M:%S") # Gets the current time and formats it as Hours:Minutes:Seconds.
    GLOBAL_TERMINAL_LOGS.append(f"[dim gray][{timestamp}][/] {msg}") # Appends the new message to the global list, adding a styled timestamp using Rich markup.
    
    if len(GLOBAL_TERMINAL_LOGS) > MAX_TERMINAL_LOGS: # Checks if the number of stored logs exceeds the allowed maximum.
        GLOBAL_TERMINAL_LOGS.pop(0) # Removes the oldest log entry (at index 0) to keep the list size capped at the maximum.

# ==========================================
# DISPLAY ENGINE MANAGEMENT
# ==========================================
def start_virtual_display(port): # Defines a function to boot the virtual display system on a specific port.
    """Boots the Xvfb virtual display and Fluxbox window manager for a specific port.""" # Docstring explaining the function.
    os.system(f"pkill -9 -f 'Xvfb :{port}'") # Executes a shell command to forcefully kill any existing Xvfb processes running on this port.
    os.system(f"pkill -9 -f 'fluxbox -display :{port}'") # Executes a shell command to forcefully kill any existing fluxbox window managers running on this port.
    time.sleep(1) # Pauses execution for 1 second to give the operating system time to clean up the killed processes.
    
    subprocess.Popen(["Xvfb", f":{port}", "-screen", "0", "1920x1080x24", "-ac"]) # Starts a new Xvfb virtual display process asynchronously in the background.
    time.sleep(1) # Pauses for 1 second to let the Xvfb display fully initialize before launching the window manager.
    
    fluxbox_dir = os.path.join(os.path.expanduser("~"), ".fluxbox") # Constructs the path to the current user's fluxbox configuration directory.
    os.makedirs(fluxbox_dir, exist_ok=True) # Creates the fluxbox configuration directory if it doesn't already exist.
    try: # Starts a try block to write custom configuration files for fluxbox.
        with open(os.path.join(fluxbox_dir, "init"), "w") as f: # Opens the fluxbox 'init' config file in write mode.
            f.write("session.screen0.toolbar.visible: false\n") # Writes a rule to hide the fluxbox taskbar, maximizing screen space.
        with open(os.path.join(fluxbox_dir, "apps"), "w") as f: # Opens the fluxbox 'apps' config file in write mode.
            f.write("[app] (name=.*)\n[Deco] {NONE}\n[end]\n") # Writes a rule to disable window decorations (borders/titlebars) for all apps.
    except Exception: # Catches any errors during file writing (e.g., permission issues).
        pass # Ignores the error; fluxbox will still run, just with default settings.
        
    subprocess.Popen(["fluxbox", "-display", f":{port}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) # Starts the fluxbox window manager asynchronously, suppressing its console output.
    push_terminal_log(f"[bold cyan]🚀 Display Engine Started on Xvfb :{port}[/]") # Logs a success message to the terminal UI indicating the display is ready.

def display_watchdog(port): # Defines a background thread function that monitors the virtual display.
    """Self-healing thread: Restarts Xvfb if Android kills it to free memory.""" # Docstring explaining the function.
    while True: # Starts an infinite loop for continuous monitoring.
        time.sleep(15) # Pauses the watchdog for 15 seconds between checks to save CPU.
        try: # Starts a try block to check if the Xvfb process is still running.
            subprocess.check_output(["pgrep", "-f", f"Xvfb :{port}"]) # Runs the 'pgrep' command to search for the Xvfb process ID. Throws an error if not found.
        except subprocess.CalledProcessError: # Catches the specific error thrown if 'pgrep' fails to find the process.
            push_terminal_log(f"[bold red]🚨 CRITICAL: Xvfb :{port} process lost! Auto-healing...[/]") # Logs an alert that the display crashed.
            start_virtual_display(port) # Calls the start function to boot a fresh instance of Xvfb and Fluxbox.

def _grab(display_port, quality=35): # Defines a function to capture a screenshot of the virtual display.
    """Zero-disk latency capture using ImageMagick directly to stdout.""" # Docstring explaining the function's optimized approach.
    env = dict(os.environ, DISPLAY=f":{display_port}") # Creates a copy of the current environment variables and sets the target DISPLAY port.
    try: # Starts a try block to use ImageMagick for memory-to-memory screen capture.
        proc = subprocess.run( # Runs the ImageMagick 'import' command.
            ["import", "-window", "root", "-quality", str(quality), "jpg:-"], # Arguments: capture the root window, set JPEG quality, and output raw bytes to standard output.
            env=env,  # Passes the customized environment variables targeting the correct display.
            capture_output=True, # Instructs subprocess to capture the stdout bytes directly into memory.
            timeout=1.0 # Sets a strict 1-second timeout so a frozen display doesn't freeze the dashboard.
        )
        if proc.returncode == 0 and len(proc.stdout) > 1000: # Checks if the command succeeded and the resulting image is larger than 1KB (verifying it's not corrupt).
            return proc.stdout # Returns the raw JPEG bytes directly from memory.
    except Exception: # Catches any errors if ImageMagick fails or times out.
        pass # Ignores the error and falls through to the backup method.

    # Fallback if ImageMagick 'import' fails
    tmpfile = os.path.join(tempfile.gettempdir(), f"_cap_{display_port}.jpg") # Generates a temporary file path for the backup capture method.
    try: # Starts a try block for the backup 'scrot' capture method.
        r = subprocess.run(["scrot", "-q", str(quality), "-z", "-o", tmpfile], env=env, timeout=1, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) # Runs 'scrot' to save a screenshot to the temp file.
        if r.returncode == 0 and os.path.exists(tmpfile): # Checks if scrot succeeded and the temp file was created.
            with open(tmpfile, "rb") as f:  # Opens the temporary JPEG file in read-binary mode.
                data = f.read() # Reads the entire file content into memory.
            os.remove(tmpfile) # Deletes the temporary file to clean up the disk.
            return data # Returns the image bytes.
    except Exception: # Catches any errors with the scrot fallback.
        pass # Ignores the error.
    
    return None # If both capture methods fail, returns None so the caller knows the frame is empty.

# ==========================================
# FLEET MANAGER CLASS
# ==========================================
class FleetManager: # Defines a class to manage a group of bots for a specific platform (e.g., all Instagram bots).
    def __init__(self, platform_name, display_port): # Initializes the FleetManager with the platform name and its assigned display port.
        self.platform = platform_name # Stores the platform name (e.g., 'instagram' or 'tiktok') as an instance variable.
        self.display_port = display_port # Stores the Xvfb port number assigned to this fleet.
        
        self.bot_dir = os.path.join(BASE_DIR, "bots", platform_name) # Constructs the path to the specific bot's root folder.
        self.data_dir = os.path.join(self.bot_dir, "data") # Constructs the path to the bot's data folder (where locks and ledger live).
        self.config_file = os.path.join(self.bot_dir, "config.json") # Constructs the path to the bot's configuration file.
        self.selectors_file = os.path.join(self.bot_dir, "selectors.json") # Constructs the path to the bot's HTML selector mapping file.
        self.bot_script = os.path.join(self.bot_dir, "bot.py") # Constructs the path to the actual Python script that executes the bot logic.
        
        self.lock_file = os.path.join(self.data_dir, "engine.lock") # Defines the path to the OS-level queue lock file.
        self.owner_file = os.path.join(self.data_dir, "engine_owner.txt") # Defines the path to the text file indicating which bot owns the lock.
        
        self.workers = {} # Initializes an empty dictionary to track the state of all bot worker processes.
        self._lock = threading.Lock() # Creates a threading lock to prevent race conditions when modifying the workers dictionary.
        self.load_accounts() # Calls the method to read config.json and populate the workers dictionary on startup.

    def _lock_age(self): # Defines a helper method to determine how long the queue has been locked.
        try:  # Starts a try block to handle file stat operations safely.
            return time.time() - os.path.getmtime(self.lock_file) # Returns the current time minus the lock file's last modified time in seconds.
        except Exception: # Catches errors if the lock file doesn't exist or is inaccessible.
            return 0 # Returns 0 seconds if the age cannot be determined.

    def get_engine_owner(self): # Defines a method to read which bot currently holds the Chrome engine lock.
        """Reads the engine owner file directly.""" # Docstring explaining the function.
        try: # Starts a try block to read files safely.
            if os.path.exists(self.owner_file): # Checks if the owner tracking file exists.
                # Stale lock fallback logic
                if self._lock_age() > 600: # Checks if the lock has been held for over 10 minutes without being updated.
                    self.force_release_lock() # Calls the function to forcibly destroy the stale lock.
                    return "" # Returns an empty string indicating no valid owner.
                with open(self.owner_file, "r") as f: # Opens the owner text file in read mode.
                    return f.read().strip() # Reads the file content, removes whitespace, and returns the username.
        except Exception: # Catches any errors during file reading.
            pass # Ignores errors and falls through.
        return "" # Returns an empty string if no owner is found or an error occurred.

    def force_release_lock(self, username=None): # Defines a method to forcibly release the queue lock.
        """Releases the lock ensuring we only kill the current platform's drivers.""" # Docstring explaining the function.
        try: # Starts a try block to safely delete files and kill processes.
            owner = self.get_engine_owner() # Calls get_engine_owner() to see who currently holds the lock.
            if username is None or owner == username or owner == "": # Checks if we are forcing a global release OR releasing a specific user's lock.
                if os.path.exists(self.lock_file): # Checks if the main lock file/directory exists.
                    if os.path.isdir(self.lock_file): # Checks if the lock is a legacy directory-based lock (from old bot.py versions).
                        import shutil # Imports shutil locally.
                        shutil.rmtree(self.lock_file, ignore_errors=True) # Deletes the legacy lock directory tree.
                    else: # If it is a new fcntl file-based lock...
                        try: os.remove(self.lock_file) # Attempts to delete the lock file.
                        except Exception: pass # Ignores errors if deletion fails.
                
                if os.path.exists(self.owner_file): # Checks if the owner tracking text file exists.
                    try: os.remove(self.owner_file) # Attempts to delete the owner text file.
                    except Exception: pass # Ignores errors if deletion fails.
            
            # Isolated killing mechanism so platforms do not kill each other's browsers
            if self.platform == "instagram": # Checks if this FleetManager controls the Instagram bots.
                os.system("pkill -9 -f 'pwoli_profiles_ig' 2>/dev/null") # Force kills all Chrome processes specifically linked to Instagram profiles.
            elif self.platform == "tiktok": # Checks if this FleetManager controls the TikTok bots.
                os.system("pkill -9 -f 'pwoli_profiles_tt' 2>/dev/null") # Force kills all Chrome processes specifically linked to TikTok profiles.
        except Exception: # Catches any unexpected errors during the force release process.
            pass # Ignores errors to prevent dashboard crashes.

    def load_accounts(self): # Defines a method to parse the bot's config.json and initialize worker states.
        try: # Starts a try block for safe file reading.
            if not os.path.exists(self.config_file): # Checks if the config.json file is missing.
                return # Exits the method silently if no config exists.
            with open(self.config_file, "r") as f: # Opens the config.json file in read mode.
                accounts = json.load(f) # Parses the JSON data into a Python list of dictionaries.
                
            for acc in accounts: # Loops through every account entry found in the configuration.
                uname = acc.get("username", "").strip() # Extracts the username, stripping whitespace.
                if uname and uname not in self.workers: # Checks if the username is valid and not already tracked in the workers dictionary.
                    self.workers[uname] = { # Creates a new state dictionary for this specific worker.
                        "status": "STOPPED", # Initial state is STOPPED.
                        "is_starting": False, # Boolean flag to prevent double-starts.
                        "process": None, # Holds the actual subprocess.Popen object when running.
                        "display_port": self.display_port, # Stores the assigned display port for this bot.
                        "start_time": None, # Tracks when the bot was started for uptime calculation.
                        "logs": [], # List to store real-time terminal output lines from the bot.
                        "log_counter": 0, # Auto-incrementing integer to give each log line a unique ID for the frontend.
                        "stats": {"success": 0, "failed": 0, "processed": 0}, # Dictionary to track upload success/fail metrics.
                        "preview_enabled": True, # Boolean flag toggling whether the dashboard fetches live image frames.
                        "latest_frame": FALLBACK_JPEG, # Stores the most recently captured JPEG bytes (defaults to the fallback image).
                        "sleep_end": None, # UNIX timestamp indicating when the bot will wake up from RAM-saver sleep.
                        "sleep_total": 0, # Total duration of the current sleep cycle (used for calculating progress bar percentage).
                    }
        except Exception as e: # Catches any JSON parsing or file read errors.
            push_terminal_log(f"[bold red][{self.platform.upper()}] Config load error: {e}[/]") # Logs the error to the rich terminal UI.

    def add_log(self, username, text): # Defines a method to append a new log line to a specific worker's history.
        w = self.workers.get(username) # Retrieves the worker's state dictionary using their username.
        if not w: # Checks if the worker doesn't exist in the state dictionary.
            return # Exits if the worker isn't found.
            
        w["logs"].append({"id": w["log_counter"], "text": str(text)}) # Appends the log text and its unique ID to the worker's log list.
        w["log_counter"] += 1 # Increments the unique ID counter for the next log.
        
        # Prevent memory overflow by clipping logs
        if len(w["logs"]) > 2000: # Checks if the worker has accumulated more than 2000 log lines.
            w["logs"] = w["logs"][-1500:] # Slices the list to keep only the 1500 most recent logs, preventing infinite RAM growth.
            
        # Push to the beautiful terminal UI
        color = "magenta" if self.platform == "instagram" else "cyan" # Selects a terminal color based on the platform.
        
        # Clean ANSI escape codes for the Rich Text parser
        clean_text = re.sub(r'\x1b\[[0-9;]*m', '', str(text)) # Uses a regular expression to strip standard bash ANSI color codes so Rich can parse it cleanly.
        
        # Add color highlights based on keywords
        if "INFO" in clean_text: # Checks if the log line contains "INFO".
            clean_text = f"[cyan]{clean_text}[/]" # Wraps the text in Rich markup to color it cyan.
        elif "OK" in clean_text or "success" in clean_text.lower(): # Checks if the log implies a successful action.
            clean_text = f"[green]{clean_text}[/]" # Wraps the text in Rich markup to color it green.
        elif "WARN" in clean_text: # Checks if the log line contains a warning.
            clean_text = f"[yellow]{clean_text}[/]" # Wraps the text in Rich markup to color it yellow.
        elif "ERROR" in clean_text or "CRITICAL" in clean_text: # Checks if the log line indicates a critical error.
            clean_text = f"[red]{clean_text}[/]" # Wraps the text in Rich markup to color it red.
            
        push_terminal_log(f"[bold {color}][{self.platform.upper()}][/] [bold white]@{username}[/] ▸ {clean_text}") # Assembles the final styled log string and pushes it to the global terminal view.

    def kill_worker(self, username): # Defines a method to safely and completely terminate a bot worker.
        w = self.workers.get(username) # Retrieves the worker's state dictionary.
        if not w: # Exits if the worker is not found.
            return # Exits the method.
            
        # Terminate Process Gracefully, then forcefully
        if w['process'] and w['process'].poll() is None: # Checks if the subprocess object exists and is currently running (poll() is None).
            try: # Starts a try block for process termination.
                os.killpg(os.getpgid(w['process'].pid), signal.SIGKILL) # Gets the Process Group ID and sends a SIGKILL to terminate the bot and all its child processes (like FFmpeg).
            except Exception: # Catches errors if killpg fails.
                try:  # Tries a direct kill as a fallback.
                    w['process'].kill() # Sends a SIGKILL directly to the main Python subprocess.
                except Exception: # Catches errors if the fallback kill fails.
                    pass # Ignores the error.
                    
        # Kill isolated profiles specific to the node
        if self.platform == "instagram": # Checks if this is an Instagram bot.
            os.system(f"pkill -9 -f 'pwoli_profiles_ig/session_{username}' 2>/dev/null") # Runs a bash command to hunt down and kill any Chrome processes specifically belonging to this user's profile.
        elif self.platform == "tiktok": # Checks if this is a TikTok bot.
            os.system(f"pkill -9 -f 'pwoli_profiles_tt/session_{username}' 2>/dev/null") # Runs a bash command to hunt down and kill any Chrome processes belonging to this TikTok profile.
            
        # Free the lock if this worker was the one holding it
        if self.get_engine_owner() == username: # Checks if the worker being killed is currently holding the global OS lock.
            self.force_release_lock(username) # Calls the method to safely destroy the lock so the queue doesn't freeze.
        
        # Clean up any interaction flags
        for flag in ("interaction.flag", "status.txt", "challenge.flag", "force_run.flag", "resume.flag"): # Loops through a list of all possible state/pause flag filenames.
            try: # Starts a try block for file deletion.
                fp = os.path.join(self.data_dir, username, flag) # Constructs the full path to the flag file for this user.
                if os.path.exists(fp): # Checks if the flag file actually exists on disk.
                    os.remove(fp) # Deletes the flag file, clearing any pause states.
            except Exception: # Catches file deletion errors.
                pass # Ignores the error.
                
        w.update({ # Updates the worker's state dictionary in memory.
            "status": "STOPPED", # Sets the UI status to STOPPED.
            "is_starting": False, # Clears the starting lock flag.
            "process": None, # Removes the reference to the dead subprocess object.
            "start_time": None, # Clears the uptime counter.
            "sleep_end": None, # Clears any active RAM-saver sleep timers.
            "sleep_total": 0 # Resets sleep duration.
        })
        self.add_log(username, f"\U0001F6D1 SYSTEM: Process tree destroyed & RAM freed.") # Logs a system message confirming termination.

    def start_worker(self, username): # Defines a method to spawn a new bot subprocess.
        with self._lock: # Acquires the threading lock to ensure thread-safe state modification.
            w = self.workers.get(username) # Retrieves the worker's state dictionary.
            if not w or w["status"] == "RUNNING" or w.get("is_starting"): # Checks if the worker is missing, already running, or currently booting up.
                return # Exits to prevent spawning duplicate processes for the same account.
            w["is_starting"] = True # Sets the flag to indicate boot sequence has started.
            
        # Sanity check to ensure clean slate
        if self.get_engine_owner() == username: # Checks if this user somehow still holds a stale lock from a previous crash.
            self.force_release_lock(username) # Destroys the stale lock before starting fresh.
        
        for flag in ("interaction.flag", "status.txt", "challenge.flag", "force_run.flag", "resume.flag"): # Loops through all state flags.
            try: # Starts a try block for safe file deletion.
                fp = os.path.join(self.data_dir, username, flag) # Constructs the flag file path.
                if os.path.exists(fp): # Checks if it exists.
                    os.remove(fp) # Deletes it, ensuring the bot starts without any inherited pause states.
            except Exception: # Catches deletion errors.
                pass # Ignores errors.
                
        w['status'] = "RUNNING" # Updates the UI status to RUNNING.
        w['start_time'] = datetime.datetime.now() # Records the exact launch time to calculate uptime.
        self.add_log(username, f"\U0001F680 SYSTEM: Added to Queue.") # Logs that the bot is initializing.
        
        def run_thread(): # Defines a local function that will run in a separate background thread.
            env = os.environ.copy() # Copies the current system environment variables.
            env["PYTHONUNBUFFERED"] = "1" # Forces Python to flush stdout instantly, bypassing the default text buffer for real-time logs.
            env["DISPLAY"] = f":{self.display_port}" # Injects the specific virtual display port so Selenium knows where to launch Chrome.
            try: # Starts a try block to handle the subprocess execution.
                # bufsize=1 enables true real-time streaming of stdout
                proc = subprocess.Popen( # Spawns the bot Python script as an independent process.
                    [PYTHON_BIN, "-u", self.bot_script, "--account", username], # Passes the executable, the unbuffered flag, the script path, and the target username.
                    stdout=subprocess.PIPE, # Captures the script's standard output.
                    stderr=subprocess.STDOUT, # Merges standard error into standard output so both appear in the logs together.
                    text=True, # Decodes the output bytes into strings automatically.
                    bufsize=1, # Sets line-buffering to ensure logs stream out instantly line-by-line.
                    env=env, # Passes the modified environment variables to the new process.
                    cwd=self.bot_dir, # Sets the Current Working Directory to the bot's specific folder.
                    preexec_fn=os.setsid # Detaches the process into its own group session, making it easier to kill the entire tree later.
                )
                w["process"] = proc # Saves the subprocess object reference to the worker state.
                w["is_starting"] = False # Clears the starting lock since execution has begun.
                
                # Stream the output line-by-line in real time
                for line in iter(proc.stdout.readline, ""): # Creates an iterator that loops indefinitely, reading stdout line by line until EOF.
                    if not line: # Checks if the line is empty (indicating the process closed its output stream).
                        break # Breaks the reading loop.
                    line = line.rstrip() # Removes trailing newline characters and whitespace from the string.
                    self.add_log(username, line) # Pushes the parsed log line to the worker's history and terminal UI.
                    
                    ll = line.lower() # Converts the log line to lowercase for easier keyword matching.
                    if "upload confirmed" in ll: # Looks for the success phrase emitted by bot.py.
                        w["stats"]["success"] += 1 # Increments the success counter in the UI.
                    elif "✗ error" in ll and "failed" in ll: # Looks for specific error phrases emitted by bot.py.
                        w["stats"]["failed"] += 1 # Increments the failure counter in the UI.
                        
                    m = re.search(r"sleeping (\d+)s", line, re.IGNORECASE) # Uses Regex to find logs declaring the RAM saver sleep duration.
                    if m: # If the regex matched...
                        w["sleep_total"] = int(m.group(1)) # Extracts the seconds as an integer and stores the total sleep duration.
                        w["sleep_end"]   = time.time() + int(m.group(1)) # Calculates the future UNIX timestamp when the bot will wake up.
                        
                proc.wait() # After the output stream closes, waits for the process to formally exit and collect its return code.
                self.add_log(username, f"\U0001F6D1 SYSTEM: Bot process ended.") # Logs that the script finished naturally.
            except Exception as e:  # Catches any errors during subprocess execution or reading.
                self.add_log(username, f"\U0001F6D1 SYSTEM CRASH: {e}") # Logs the system crash error message.
            finally: # This block always runs when the thread terminates, whether naturally or via exception.
                self.kill_worker(username) # Calls kill_worker to ensure all resources are completely wiped clean.
                
        threading.Thread(target=run_thread, daemon=True, name=f"worker-{self.platform}-{username}").start() # Spawns the run_thread function as a background daemon thread.

    def watchdog_loop(self): # Defines a method to run endlessly and police the queue locks.
        """Validates that a lock isn't permanently stuck if a thread completely crashes.""" # Docstring for the watchdog.
        while True: # Starts an infinite loop.
            time.sleep(60) # Pauses for 60 seconds between checks.
            try: # Starts a try block for safe file checks.
                owner = self.get_engine_owner() # Retrieves the username of the bot currently holding the lock.
                if owner and owner in self.workers: # If there is an owner and it's a known worker...
                    if self._lock_age() > 600: # Checks if the lock file hasn't been touched in over 10 minutes.
                        if self.workers[owner].get("process") is None or self.workers[owner].get("process").poll() is not None: # Checks if the owner's subprocess is actually dead.
                            self.force_release_lock() # Forcefully releases the orphaned lock.
                            self.add_log(owner, f"\u26A0\uFE0F WATCHDOG: Released stale engine lock.") # Logs the intervention.
                elif owner and self._lock_age() > 600: # If the owner is unknown but the lock is older than 10 minutes...
                    self.force_release_lock() # Forcefully releases the orphaned lock to unblock the queue.
            except Exception: # Catches any errors during the watchdog checks.
                pass # Ignores errors and tries again in 60 seconds.

    def capture_loop(self): # Defines a method to continuously capture screenshots of the virtual display.
        """High-speed isolated thread for uninterrupted, low-latency live preview.""" # Docstring explaining the loop.
        while True: # Starts an infinite loop.
            try: # Starts a try block for safe execution.
                owner = self.get_engine_owner() # Finds out which bot currently owns the Chrome display engine.
                if owner and owner in self.workers: # If a known worker is actively rendering...
                    w = self.workers[owner] # Retrieves the worker's state dictionary.
                    status = self.computed_status(owner, w) # Calculates the exact UI state of the worker.
                    # Capture frames if the engine is open (even during manual pause or captcha)
                    if status in ["RENDERING", "MANUAL OVERRIDE", "ERROR PAUSE", "CHALLENGE"] and w["preview_enabled"]: # Checks if the display is actively in use AND the UI preview switch is toggled on.
                        frame = _grab(self.display_port, quality=35) # Calls the ImageMagick grab function to capture a highly compressed JPEG from the specific port.
                        if frame: # If bytes were successfully returned...
                            w["latest_frame"] = frame # Updates the worker's state with the fresh image bytes.
            except Exception: # Catches any errors during capture.
                pass # Ignores the error.
            # 30 FPS target
            time.sleep(0.033) # Sleeps for ~33 milliseconds to maintain a steady ~30 frames per second capture rate.

    def computed_status(self, uname, w): # Defines a method to calculate the exact state of a bot for the UI based on physical files.
        """Determines the exact UI status based on flags and locks.""" # Docstring.
        if w["status"] == "STOPPED": # Checks if the base state is stopped.
            return "STOPPED" # Returns STOPPED.
            
        if w.get("process") is not None and w.get("process").poll() is not None: # Checks if the subprocess has a return code (meaning it exited unexpectedly).
            return "CRASHED" # Returns CRASHED.
            
        acct_dir = os.path.join(self.data_dir, uname) # Constructs the path to the user's data folder.
        
        # Check for TikTok Captcha Challenge
        if os.path.exists(os.path.join(acct_dir, "challenge.flag")):  # Checks if the bot spawned a challenge flag file.
            return "CHALLENGE" # Returns CHALLENGE to turn the UI yellow.
            
        # Check for User Interacting
        if os.path.exists(os.path.join(acct_dir, "interaction.flag")): # Checks if the dashboard UI spawned an interaction flag.
            try: # Try block to read the file.
                with open(os.path.join(acct_dir, "interaction.flag")) as f:  # Opens the interaction flag.
                    last = float(f.read().strip()) # Reads the UNIX timestamp inside it.
                if time.time() - last < 90:  # Checks if the timestamp is less than 90 seconds old.
                    return "MANUAL OVERRIDE" # Returns MANUAL OVERRIDE to show the user is driving.
                else: # If the timestamp is older than 90 seconds (stale)...
                    os.remove(os.path.join(acct_dir, "interaction.flag")) # Deletes the stale flag.
            except Exception: # Catches file read errors.
                pass # Ignores.
                
        # Check for generic error pause
        if os.path.exists(os.path.join(acct_dir, "status.txt")): # Checks if a generic status file exists.
            try: # Try block to read the file.
                with open(os.path.join(acct_dir, "status.txt")) as f: # Opens the status text file.
                    if f.read().strip() == "ERROR_PAUSED":  # Checks if the contents explicitly declare an error pause state.
                        return "ERROR PAUSE" # Returns ERROR PAUSE to turn the UI red.
            except Exception: # Catches read errors.
                pass # Ignores.
                
        # Check if it holds the OS Lock
        if self.get_engine_owner() == uname:  # Calls get_engine_owner() to see if this bot holds the queue lock.
            return "RENDERING" # Returns RENDERING to show it is actively manipulating the browser.
            
        # Check if it is gracefully sleeping between runs
        if w.get("sleep_end") and time.time() < w.get("sleep_end"):  # Checks if a future sleep deadline is set and hasn't passed yet.
            return "SLEEPING" # Returns SLEEPING to show the RAM saver overlay.
            
        # Default state
        return "IN QUEUE" # If no other state matches, it is waiting in line.


# --- INITIALIZE BOTH FLEETS ---
fleets = { # Creates a dictionary holding the two FleetManager instances.
    "ig": FleetManager("instagram", 99), # Initializes the Instagram fleet manager mapped to Xvfb port 99.
    "tt": FleetManager("tiktok", 100) # Initializes the TikTok fleet manager mapped to Xvfb port 100.
}

_VIEWED_ACCOUNT = None # Global variable to track which account the user is currently viewing in the web frontend.

# ==========================================
# FLASK API ROUTES
# ==========================================

@app.before_request # Flask decorator to run this function before every single incoming HTTP request.
def handle_preflight(): # Defines a function to handle CORS (Cross-Origin Resource Sharing) preflight requests.
    """Bypasses CORS strict preflight checks that cause 'Failed to fetch' errors.""" # Docstring.
    if request.method == "OPTIONS": # Checks if the browser is sending an HTTP OPTIONS request (preflight).
        response = Response() # Creates an empty HTTP response object.
        response.headers["Access-Control-Allow-Origin"] = "*" # Adds a header allowing any origin domain to connect.
        response.headers["Access-Control-Allow-Headers"] = "Content-Type,Authorization" # Adds a header allowing specific custom headers.
        response.headers["Access-Control-Allow-Methods"] = "GET,PUT,POST,DELETE,OPTIONS" # Adds a header allowing all HTTP methods.
        return response # Returns the prepared response, skipping the actual route logic.

@app.after_request # Flask decorator to run this function right before sending an HTTP response to the client.
def _cors(response): # Defines a function to append CORS headers to every outbound response.
    response.headers["Access-Control-Allow-Origin"] = "*" # Allows any origin to read the response.
    response.headers["Access-Control-Allow-Headers"] = "Content-Type,Authorization" # Approves the headers.
    response.headers["Access-Control-Allow-Methods"] = "GET,PUT,POST,DELETE,OPTIONS" # Approves the methods.
    return response # Returns the modified response object back to the browser.

@app.errorhandler(Exception) # Flask decorator to catch any unhandled Python exceptions during a route execution.
def handle_exception(e): # Defines the error handling function, receiving the exception object 'e'.
    """Graceful JSON fallback to prevent broken UI when a Route is missing (e.g. 404).""" # Docstring.
    if isinstance(e, HTTPException): # Checks if the error is a standard web HTTP error (like 404 Not Found).
        response = jsonify({"success": False, "error": e.description}) # Formats the HTTP error description into a standardized JSON packet.
        response.status_code = e.code # Sets the response status code to match the HTTP error code.
    else: # If the error is a raw Python crash (like syntax error or ValueError)...
        push_terminal_log(f"[bold red]Flask Error:[/] {str(e)}") # Logs the crash to the rich terminal UI for the developer to see.
        response = jsonify({"success": False, "error": str(e)}) # Formats the raw Python exception string into the JSON packet.
        response.status_code = 500 # Sets the HTTP status code to 500 Internal Server Error.
        
    response.headers["Access-Control-Allow-Origin"] = "*" # Appends CORS headers so the frontend JS can still read the error message.
    return response # Returns the JSON error response to the client.

@app.route('/favicon.ico') # Flask decorator mapping the root favicon request URL.
def favicon(): # Defines the function.
    """Silences the annoying 404 favicon logs in your terminal.""" # Docstring.
    return Response(status=204) # Returns a HTTP 204 No Content response, fulfilling the request instantly without throwing a 404 error.

@app.route("/") # Flask decorator mapping the root URL path (/) to this function.
def index(): # Defines the function that serves the main HTML dashboard.
    if os.path.exists(DASHBOARD_HTML_FILE): # Checks if the dashboard.html file exists on the hard drive.
        with open(DASHBOARD_HTML_FILE, "r", encoding="utf-8") as f:  # Opens the HTML file in read mode with UTF-8 encoding.
            return f.read() # Reads the entire HTML file as a string and sends it to the user's browser.
    return "<h1>dashboard.html not found</h1>", 404 # If the file is missing, returns a basic HTML error message and a 404 status code.

@app.route("/api/stream/<platform>/<username>") # Flask decorator mapping a dynamic URL with variables for platform and username.
def api_stream(platform, username): # Defines the function, accepting the URL variables as arguments.
    """Native MJPEG stream. Zero JS overhead, persistent connection.""" # Docstring explaining the streaming technique.
    fleet = fleets.get(platform) # Looks up the correct FleetManager based on the platform string in the URL.
    if not fleet: # If the platform string is invalid...
        return Response(FALLBACK_JPEG, mimetype="image/jpeg") # Immediately return the static fallback error image.

    def generate(): # Defines a generator function inside the route to continuously yield image frames.
        last_frame = None # Initializes a variable to track the previous frame so we don't send duplicate images.
        while True: # Starts an infinite loop to keep the HTTP connection alive forever.
            w = fleet.workers.get(username) # Fetches the state dictionary for the requested user.
            status = fleet.computed_status(username, w) if w else "" # Computes the real-time status of the bot.
            
            # Prevent streaming if the process isn't active to save CPU
            if not w or status not in ["RENDERING", "MANUAL OVERRIDE", "ERROR PAUSE", "CHALLENGE"] or not w["preview_enabled"]: # If the bot shouldn't have a display right now...
                time.sleep(0.5) # Sleep for half a second to throttle CPU usage.
                continue # Skip the rest of the loop and start over.
            
            frame = w.get("latest_frame") # Retrieves the most recent JPEG bytes from the worker's state dictionary.
            if frame and frame != last_frame: # Checks if the frame exists and is different from the frame we just sent.
                last_frame = frame # Updates the tracking variable to the new frame.
                yield (b'--frame\r\n' # Yields a byte string forming the boundary marker for the multipart HTTP stream.
                       b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n') # Appends the MIME type header, the raw JPEG bytes, and the newline separator.
            time.sleep(0.033) # Cap at ~30 FPS to save bandwidth and CPU, matching the capture loop speed.
            
    return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame') # Returns the generator wrapped in a Flask Response, setting the special MJPEG MIME type that tells the browser to constantly replace the image.

@app.route("/api/status", methods=["POST"]) # Flask decorator mapping the POST request to fetch system status.
def api_status(): # Defines the status API function.
    global _VIEWED_ACCOUNT # Declares intent to modify the global variable tracking the viewed account.
    data = request.json or {} # Parses the incoming JSON body, defaulting to an empty dict if missing.
    platform = data.get("platform", "ig") # Extracts the requested platform name, defaulting to Instagram.
    fleet = fleets.get(platform) # Fetches the corresponding FleetManager.
    
    if not fleet: # If the platform is invalid...
        return jsonify({"error": "Invalid platform"}) # Return a JSON error packet.
        
    fleet.load_accounts() # Calls load_accounts() to pick up any new accounts added to config.json manually.
    _VIEWED_ACCOUNT = data.get("active_account") # Updates the global variable with the username the UI is currently looking at.
    last_indices = data.get("last_indices", {}) # Extracts a dictionary telling the server which logs the client already has downloaded.
    now_ts = time.time() # Gets the current UNIX timestamp.
    active_engine = fleet.get_engine_owner() # Asks the OS who currently owns the queue lock.

    payload = {"workers": {}, "engine_owner": active_engine} # Prepares the base dictionary that will be sent back as JSON.
    
    for uname, w in fleet.workers.items(): # Loops over every worker tracked by the FleetManager.
        status = fleet.computed_status(uname, w) # Computes the worker's precise UI status.
        uptime_str = "00:00:00" # Defaults the uptime string to zero.
        
        if w["start_time"] and w["status"] == "RUNNING": # Checks if the bot is actually active and has a recorded start time.
            diff = max(0, int((datetime.datetime.now() - w["start_time"]).total_seconds())) # Calculates total seconds elapsed since start_time, preventing negative numbers.
            m, s = divmod(diff, 60) # Divides total seconds by 60 to get total minutes, leaving the remainder as seconds.
            h, m = divmod(m, 60) # Divides total minutes by 60 to get hours, leaving the remainder as minutes.
            uptime_str = f"{h:02d}:{m:02d}:{s:02d}" # Formats the hours, minutes, and seconds into a zero-padded string (HH:MM:SS).

        sleep_end = w.get("sleep_end") or 0 # Safely extracts the sleep deadline timestamp, defaulting to 0.
        sleep_total = w.get("sleep_total") or 0 # Safely extracts the total expected sleep duration, defaulting to 0.
        sleep_left = max(0.0, sleep_end - now_ts) if sleep_end else 0.0 # Calculates seconds remaining in sleep, clamped at 0 so it doesn't go negative.
        sleep_pct = (1 - sleep_left / sleep_total) * 100 if sleep_total > 0 else 0 # Calculates the percentage completion of the sleep cycle for the progress bar.

        last_idx = last_indices.get(uname, 0) # Retrieves the ID of the last log line the client received for this specific user.
        new_logs = [log["text"] for log in w["logs"] if log["id"] >= last_idx] # Uses a list comprehension to extract only the text of logs whose ID is greater than or equal to the client's last seen index.

        payload["workers"][uname] = { # Populates the payload dictionary with this specific worker's aggregated data.
            "status": status, # Injects the computed status.
            "display": fleet.display_port, # Injects the assigned virtual display port.
            "uptime": uptime_str, # Injects the formatted HH:MM:SS string.
            "stats": w["stats"], # Injects the success/fail integer dictionary.
            "preview_enabled": w["preview_enabled"], # Injects the boolean UI toggle state.
            "new_logs": new_logs, # Injects the array of newly generated terminal log strings.
            "next_idx": w["log_counter"], # Injects the latest log counter ID so the client knows what to ask for next time.
            "sleep_left": int(sleep_left), # Injects the remaining seconds as an integer.
            "sleep_pct": round(min(100, max(0, sleep_pct)), 1), # Injects the progress bar percentage, clamped to 0-100 and rounded to 1 decimal place.
        }
    return jsonify(payload) # Converts the huge payload dictionary into a JSON string and sends it to the browser.

@app.route("/api/action", methods=["POST"]) # Flask decorator mapping POST requests for controlling the bots.
def api_action(): # Defines the action API function.
    data = request.json or {} # Parses the incoming JSON payload.
    platform = data.get("platform", "ig") # Extracts the target platform.
    fleet = fleets.get(platform) # Locates the correct FleetManager.
    if not fleet:  # If invalid platform...
        return jsonify({"success": False, "error": "Invalid platform"}) # Returns a JSON error.
    
    action = data.get("action", "") # Extracts the specific command requested (e.g., 'start', 'stop').
    username = data.get("username", "") # Extracts the target account username.

    if action == "start_all": # Checks if the command is to launch the entire fleet.
        fleet.load_accounts() # Reloads the config just in case.
        for u in list(fleet.workers.keys()): # Loops through every known username.
            if fleet.workers[u]["status"] == "STOPPED": # If the bot is offline...
                fleet.start_worker(u) # Spawns a new bot process for that user.
                time.sleep(1)  # Sleeps for 1 second to prevent spiking the CPU by launching 20 Chromes simultaneously.
        return jsonify({"success": True}) # Returns a JSON success acknowledgement.

    if action == "stop_all": # Checks if the command is to kill the entire fleet.
        for u in list(fleet.workers.keys()):  # Loops through every known username.
            fleet.kill_worker(u) # Triggers the deep-kill process for that user's tree.
        fleet.force_release_lock()    # Demolishes the global queue lock to reset the system state.
        return jsonify({"success": True}) # Returns success.

    if action == "release_lock": # Checks if the command is to manually force the queue open.
        fleet.force_release_lock() # Calls the force release method.
        return jsonify({"success": True}) # Returns success.

    if not username or username not in fleet.workers:  # Validation check: if targeting a single user, ensure the username is valid.
        return jsonify({"success": False}) # Silently returns failure if username is bad.

    if action == "start":  # If the command is to start a specific bot...
        fleet.start_worker(username) # Spawns the bot process.
    elif action == "stop":  # If the command is to stop a specific bot...
        fleet.kill_worker(username) # Terminates the bot process.
    elif action == "restart":  # If the command is to restart a crashed bot...
        fleet.kill_worker(username) # Kills it first to ensure total clean state.
        time.sleep(2) # Waits 2 seconds for OS to clear file descriptors and RAM.
        fleet.start_worker(username) # Starts it fresh.
    elif action == "force_run": # If the command is to interrupt a sleeping bot and force it to run now...
        os.makedirs(os.path.join(fleet.data_dir, username), exist_ok=True) # Ensures the data directory exists.
        with open(os.path.join(fleet.data_dir, username, "force_run.flag"), "w") as f:  # Creates a specific physical flag file on disk.
            f.write("run") # Writes placeholder text to the flag. The python bot script is checking for this file's existence in a loop.
        fleet.workers[username]["sleep_end"] = None # Clears the dashboard's knowledge of the sleep timer immediately for UI snappiness.
        fleet.workers[username]["sleep_total"] = 0 # Resets sleep duration.
    elif action == "resume": # If the command is to release a bot from a manual pause or captcha freeze...
        try:  # Try block.
            os.remove(os.path.join(fleet.data_dir, username, "challenge.flag")) # Deletes the physical captcha flag file.
        except Exception:  # Catch block.
            pass # Ignore errors if it didn't exist.
        try:  # Try block.
            os.remove(os.path.join(fleet.data_dir, username, "status.txt")) # Deletes the generic physical error text file.
        except Exception:  # Catch block.
            pass # Ignore errors.
        with open(os.path.join(fleet.data_dir, username, "resume.flag"), "w") as f:  # Creates the physical resume flag file, which the bot is waiting for in a while loop.
            f.write("run") # Writes placeholder text to the flag.
    elif action == "clear_logs": # If the command is to empty the terminal window...
        fleet.workers[username]["logs"] = [] # Wipes the array in RAM.
        fleet.workers[username]["log_counter"] = 0 # Resets the increment ID back to zero.
    elif action == "toggle_preview": # If the command is to turn the video feed on/off...
        fleet.workers[username]["preview_enabled"] = not fleet.workers[username]["preview_enabled"] # Inverts the boolean state.

    return jsonify({"success": True}) # Returns success to close out the request.

def _flag_interaction(fleet, username): # Defines an internal helper function to register a user input action.
    """Updates the interaction flag with the current timestamp to reset the 90s timer.""" # Docstring.
    try: # Starts try block for file IO.
        flag_path = os.path.join(fleet.data_dir, username, "interaction.flag") # Constructs the path to the interaction flag.
        os.makedirs(os.path.dirname(flag_path), exist_ok=True) # Ensures the folder exists.
        with open(flag_path, "w") as f:  # Opens the flag file for writing.
            f.write(str(time.time())) # Overwrites the file with the exact current UNIX timestamp. The bot checks this to pause automation.
    except Exception: # Catches errors.
        pass # Ignores.

def _handle_xdotool(data, xdotool_args): # Defines a master helper function to execute simulated mouse/keyboard events on the virtual display.
    platform = data.get("platform", "ig") # Extracts the platform.
    fleet = fleets.get(platform) # Gets the FleetManager.
    if not fleet:  # If invalid platform...
        return jsonify({"success": False, "error": "Invalid platform"}) # Returns error.
        
    username = data.get("username", "") # Extracts target username.
    if fleet.get_engine_owner() != username:  # Security check: prevents sending clicks to a bot that isn't currently displayed on screen.
        return jsonify({"success": False, "error": "Account is not currently rendering."}) # Returns an error blocking the action.
        
    _flag_interaction(fleet, username) # Calls the helper to drop the pause flag so the bot stops moving the mouse while the human is driving.
    env = dict(os.environ, DISPLAY=f":{fleet.display_port}") # Prepares environment variables specifically targeting the Fleet's Xvfb display port.
    subprocess.Popen(xdotool_args, env=env) # Executes the raw xdotool command as a detached background process to prevent lagging the dashboard.
    return jsonify({"success": True}) # Returns JSON success.

@app.route("/api/click", methods=["POST"]) # Flask decorator mapping the POST click endpoint.
def api_click(): # Defines the click handler function.
    data = request.json or {} # Parses JSON payload.
    x = str(int(data.get("x", 0))) # Extracts the X coordinate as an integer, then casts to string for the command line.
    y = str(int(data.get("y", 0))) # Extracts the Y coordinate as an integer, then casts to string.
    return _handle_xdotool(data, ["xdotool", "mousemove", "--sync", x, y, "sleep", "0.05", "click", "1"]) # Uses the helper to run xdotool: move mouse instantly, wait 50ms, then trigger a left click (button 1).

@app.route("/api/type", methods=["POST"]) # Flask decorator mapping the POST type text endpoint.
def api_type(): # Defines the type handler function.
    data = request.json or {} # Parses JSON payload.
    text = data.get("text", "") # Extracts the full string of text the user typed into the dialog box.
    return _handle_xdotool(data, ["xdotool", "type", "--clearmodifiers", "--delay", "100", "--", text]) # Uses the helper to run xdotool: clear held keys, add 100ms delay between keypresses to bypass bot detection, and type the raw string.

@app.route("/api/key", methods=["POST"]) # Flask decorator mapping the POST single key endpoint.
def api_key(): # Defines the keypress handler function.
    data = request.json or {} # Parses JSON payload.
    key = data.get("key", "Return") # Extracts the specific key name (e.g., 'Escape', 'Return', 'ctrl+c').
    return _handle_xdotool(data, ["xdotool", "key", "--clearmodifiers", key]) # Uses the helper to run xdotool to trigger that exact key combination.

@app.route("/api/scroll", methods=["POST"]) # Flask decorator mapping the POST scroll endpoint.
def api_scroll(): # Defines the scroll handler function.
    data = request.json or {} # Parses JSON payload.
    platform = data.get("platform", "ig") # Extracts platform.
    fleet = fleets.get(platform) # Gets FleetManager.
    if not fleet:  # If invalid...
        return jsonify({"success": False, "error": "Invalid platform"}) # Returns error.
        
    username = data.get("username", "") # Extracts username.
    if fleet.get_engine_owner() != username:  # Security check: ensures target holds the display lock.
        return jsonify({"success": False, "error": "Account is not currently rendering."}) # Returns error.
        
    _flag_interaction(fleet, username) # Drops interaction flag to pause automation.
    btn = "5" if data.get("direction") == "down" else "4" # Translates the string 'down' or 'up' to xdotool mouse button codes (4 is wheel up, 5 is wheel down).
    env = dict(os.environ, DISPLAY=f":{fleet.display_port}") # Prepares env targeting the virtual display.
    
    for _ in range(5): # Loops 5 times to create a larger, smoother scroll movement.
        subprocess.run(["xdotool", "click", btn], env=env) # Runs xdotool to trigger a single scroll wheel tick.
        time.sleep(0.06) # Adds a 60 millisecond delay between ticks to simulate a human rolling the mouse wheel.
    return jsonify({"success": True}) # Returns success.

@app.route("/api/config/<platform>", methods=["GET", "POST"]) # Flask decorator handling both reading and writing the configuration JSON file.
def api_config(platform): # Defines the config handler function.
    fleet = fleets.get(platform) # Finds the correct FleetManager.
    if not fleet:  # If invalid...
        return jsonify({"success": False, "error": "Invalid platform"}) # Error.
    
    if request.method == "GET": # Checks if the request is trying to READ the config.
        content = "[]" # Defaults the content to an empty array.
        if os.path.exists(fleet.config_file): # Checks if the config file exists on disk.
            with open(fleet.config_file, "r") as f:  # Opens it in read mode.
                content = f.read() # Reads the raw text.
        return jsonify({"success": True, "config": content}) # Returns the raw JSON text inside the response packet.
        
    try: # If the request is a POST (trying to WRITE a new config), start a try block.
        raw = (request.json or {}).get("config", "[]") # Extracts the raw text string submitted by the frontend text editor.
        with open(fleet.config_file, "w") as f:  # Opens the actual config file in overwrite mode.
            json.dump(json.loads(raw), f, indent=2) # Parses the submitted string into a Python dict to validate syntax, then writes it back out to the file with pretty 2-space indentation.
        fleet.load_accounts() # Triggers the FleetManager to rescan the newly saved config file to pick up new accounts instantly.
        return jsonify({"success": True}) # Returns success.
    except Exception as e:  # Catches any JSON syntax errors or file permission issues.
        return jsonify({"success": False, "error": str(e)}) # Returns the specific Python error string to the frontend to alert the user of syntax mistakes.

@app.route("/api/selectors/<platform>", methods=["GET", "POST"]) # Flask decorator mapping the selector mapping editor.
def api_selectors(platform): # Defines the selector handler.
    fleet = fleets.get(platform) # Gets FleetManager.
    if not fleet:  # Validation.
        return jsonify({"success": False, "error": "Invalid platform"}) # Error.

    if request.method == "GET": # If request is a READ.
        content = "{}" # Default empty object.
        if os.path.exists(fleet.selectors_file): # If file exists.
            with open(fleet.selectors_file, "r") as f:  # Open it.
                content = f.read() # Read string.
        return jsonify({"success": True, "selectors": content}) # Return string payload.
        
    try: # If request is a WRITE.
        raw = (request.json or {}).get("selectors", "{}") # Extract string from payload.
        with open(fleet.selectors_file, "w") as f:  # Open file for overwriting.
            json.dump(json.loads(raw), f, indent=4) # Validate JSON syntax and write back out pretty-printed.
        return jsonify({"success": True}) # Return success.
    except Exception as e:  # Catch JSON syntax errors.
        return jsonify({"success": False, "error": str(e)}) # Return error string.

@app.route("/api/bot_script/<platform>", methods=["GET", "POST"]) # Flask decorator mapping the Over-The-Air Python code editor.
def api_bot_script(platform): # Defines the script handler.
    fleet = fleets.get(platform) # Gets FleetManager.
    if not fleet:  # Validation.
        return jsonify({"success": False, "error": "Invalid platform"}) # Error.

    if request.method == "GET": # If request is a READ.
        content = "" # Default empty string.
        if os.path.exists(fleet.bot_script): # If bot.py exists.
            with open(fleet.bot_script, "r", encoding="utf-8") as f:  # Open it with explicit UTF-8 to handle emojis.
                content = f.read() # Read entire source code as text.
        return jsonify({"success": True, "script": content}) # Return source code string.
        
    try: # If request is a WRITE.
        raw = (request.json or {}).get("script", "") # Extract updated source code from payload.
        if not raw.strip(): # Security check: ensures the user didn't accidentally submit an entirely blank script.
            return jsonify({"success": False, "error": "Script cannot be empty."}) # Reject empty submissions.
            
        if os.path.exists(fleet.bot_script): # Checks if the old script exists.
            shutil.copy(fleet.bot_script, fleet.bot_script + ".bak") # Creates a local backup file (.bak) just in case the user breaks the engine logic.
            
        with open(fleet.bot_script, "w", encoding="utf-8") as f:  # Opens the bot.py file for overwriting with UTF-8 encoding.
            f.write(raw) # Writes the raw user-submitted string directly to the file without parsing.
            
        return jsonify({"success": True}) # Returns success.
    except Exception as e:  # Catches file IO errors.
        return jsonify({"success": False, "error": str(e)}) # Returns error.

@app.route("/api/diagnostics/<platform>", methods=["GET"]) # Flask decorator for the system health check route.
def api_diagnostics(platform): # Defines the diagnostic handler.
    import shutil as _shutil # Locally imports shutil as an alias to avoid namespace collisions.
    fleet = fleets.get(platform) # Gets FleetManager.
    if not fleet:  # Validation.
        return jsonify({"error": "Invalid platform"}) # Error.
        
    return jsonify({ # Constructs and returns a JSON dictionary answering a checklist of critical system health metrics.
        "bot_exists":   os.path.exists(fleet.bot_script), # Boolean indicating if bot.py is physically present.
        "xvfb":         _shutil.which("Xvfb") is not None, # Boolean indicating if the Xvfb executable is installed on the OS.
        "xdotool":      _shutil.which("xdotool") is not None, # Boolean indicating if the xdotool executable is installed.
        "chromium":     _shutil.which("chromium") is not None or _shutil.which("chromium-browser") is not None, # Boolean indicating if the Chrome browser is installed.
        "chromedriver": _shutil.which("chromedriver") is not None, # Boolean indicating if the Selenium Chromedriver bridge is installed.
        "ffmpeg":       _shutil.which("ffmpeg") is not None or os.path.exists("/data/data/com.termux/files/usr/bin/ffmpeg"), # Boolean checking standard paths and termux-specific paths for FFmpeg.
        "engine_lock":  os.path.exists(fleet.lock_file), # Boolean indicating if the physical queue lock exists right now.
        "engine_owner": fleet.get_engine_owner(), # String stating which bot owns the lock currently.
    })

# ==========================================
# RICH TERMINAL UI ENGINE
# ==========================================
def generate_tui(): # Defines a function that calculates and redraws the state of the Rich terminal UI on every tick.
    """Generates the dynamic Rich layout for the terminal.""" # Docstring.
    layout = Layout() # Creates a base Layout object which represents the full terminal screen.
    layout.split_column( # Splits the main layout vertically into three distinct horizontal sections.
        Layout(name="header", size=10), # Creates a fixed header section that takes exactly 10 lines of vertical space.
        Layout(name="main", ratio=1), # Creates a flexible main section that expands to fill all remaining middle space (ratio=1).
        Layout(name="footer", size=15) # Creates a fixed footer section that takes exactly 15 lines of vertical space.
    )

    # Header
    header_text = """[bold cyan]
    ██████╗ ██╗    ██╗██████╗ ██╗     ██╗    ██╗   ██╗███████╗
    ██╔══██╗██║    ██║██╔═══██╗██║     ██║    ██║   ██║██╔════╝
    ██████╔╝██║ █╗ ██║██║   ██║██║     ██║    ██║   ██║███████╗
    ██╔═══╝ ██║███╗██║██║   ██║██║     ██║    ╚██╗ ██╔╝╚════██║
    ██║     ╚███╔███╔╝╚██████╔╝███████╗██║     ╚████╔╝ ███████║
    ╚═╝      ╚══╝╚══╝  ╚═════╝ ╚══════╝╚═╝      ╚═══╝  ╚══════╝
    [/][bold magenta]ENTERPRISE COMMAND CENTER[/] | [bold green]v18.0 DUAL-CORE ENGINE[/]
    """ # Multi-line string containing ASCII art and branding, embedded with Rich markup tags for coloring (cyan, magenta, green).
    layout["header"].update(Align.center(Text.from_markup(header_text))) # Renders the ASCII art text, centers it horizontally, and assigns it to the header layout box.

    # Main Table
    table = Table(show_header=True, header_style="bold white", expand=True, border_style="bright_black") # Initializes a Rich Table object with styled headers, expanding to fill available width, and dark grey borders.
    table.add_column("PLATFORM", justify="center", width=10) # Adds the first column for platform name.
    table.add_column("OPERATIVE", style="cyan", width=25) # Adds a column for the username, defaulting text to cyan.
    table.add_column("STATUS", justify="center", width=20) # Adds a column for the UI status string.
    table.add_column("UPTIME", justify="center", width=12) # Adds a column for the HH:MM:SS timer.
    table.add_column("SUCCESS", justify="center", style="green", width=10) # Adds a column for successful uploads, defaulting to green.
    table.add_column("FAIL", justify="center", style="red", width=10) # Adds a column for failed uploads, defaulting to red.
    table.add_column("PROGRESS", justify="left") # Adds a column for the progress bar or queue status.

    for p_name, fleet in fleets.items(): # Loops over both the Instagram and TikTok fleets.
        p_color = "magenta" if p_name == "ig" else "cyan" # Assigns a specific aesthetic color based on the platform.
        p_label = f"[bold {p_color}]{p_name.upper()}[/]" # Generates a marked-up label for the table column.
        
        for uname, w in fleet.workers.items(): # Loops through every tracked worker in this specific fleet.
            status = fleet.computed_status(uname, w) # Fetches the current logical status.
            
            # Status Formatting
            if status == "RENDERING": s_fmt = f"[bold {p_color}]⚙ RENDERING[/]" # Applies active color styling.
            elif status == "SLEEPING": s_fmt = "[bold blue]zZz SLEEPING[/]" # Applies blue sleeping styling.
            elif status == "CRASHED": s_fmt = "[bold red]✗ CRASHED[/]" # Applies red error styling.
            elif status == "CHALLENGE": s_fmt = "[bold yellow]⚠ CAPTCHA[/]" # Applies yellow warning styling.
            elif status == "MANUAL OVERRIDE": s_fmt = "[bold yellow]✋ MANUAL[/]" # Applies yellow warning styling.
            elif status == "ERROR PAUSE": s_fmt = "[bold red]🚨 ERROR PAUSE[/]" # Applies red error styling.
            elif status == "IN QUEUE": s_fmt = "[dim white]⏳ IN QUEUE[/]" # Applies dimmed grey queue styling.
            else: s_fmt = f"[dim gray]{status}[/]" # Fallback styling.

            # Uptime
            uptime_str = "00:00:00" # Defaults uptime display.
            if w["start_time"] and w["status"] == "RUNNING": # If the bot is active...
                diff = max(0, int((datetime.datetime.now() - w["start_time"]).total_seconds())) # Calculate seconds.
                m, s = divmod(diff, 60) # Math for minutes/seconds.
                h, m = divmod(m, 60) # Math for hours.
                uptime_str = f"{h:02d}:{m:02d}:{s:02d}" # Format string.

            # Progress Bar (for sleeping)
            prog_str = "" # Defaults the progress column to empty.
            if status == "SLEEPING" and w.get("sleep_total", 0) > 0: # Checks if the bot is currently in a RAM-saving sleep.
                now_ts = time.time() # Gets current time.
                sleep_left = max(0.0, w["sleep_end"] - now_ts) # Computes remaining seconds.
                pct = 1.0 - (sleep_left / w["sleep_total"]) # Computes decimal completion percentage (0.0 to 1.0).
                filled = int(pct * 20) # Converts percentage into a physical number of blocks out of 20 total.
                bar = "█" * filled + "░" * (20 - filled) # Generates a string combining solid blocks for filled space and shaded blocks for empty space.
                prog_str = f"[blue]{bar}[/] {int(sleep_left)}s" # Assembles the final string with the timer appended.
            elif status == "RENDERING": # If actively holding the lock...
                prog_str = f"[bold {p_color}]Active on Xvfb :{fleet.display_port}[/]" # Displays a message indicating it holds the display engine.

            table.add_row( # Adds all calculated values as a single row to the Rich table.
                p_label, # Platform column.
                f"@{uname}", # Operative column.
                s_fmt, # Status column.
                uptime_str, # Uptime column.
                str(w["stats"]["success"]), # Success column.
                str(w["stats"]["failed"]), # Fail column.
                prog_str # Progress column.
            )

    layout["main"].update(Panel(table, title="[bold white]FLEET STATUS[/]", border_style="bright_black")) # Wraps the completed table inside a bordered panel and assigns it to the middle layout box.

    # Footer Logs
    log_text = "\n".join(GLOBAL_TERMINAL_LOGS) # Combines the array of recent log strings into a single large string separated by newlines.
    layout["footer"].update(Panel(Text.from_markup(log_text), title="[bold white]SYSTEM LOGS[/]", border_style="bright_black")) # Wraps the text inside a bordered panel and assigns it to the bottom layout box.

    return layout # Returns the fully calculated layout object to the Rich Live renderer.

if __name__ == "__main__": # A Python guard ensuring the following block only runs if this script is executed directly (not imported as a module).
    # 1. Start Displays & Reset Locks
    for p, f in fleets.items(): # Loops through both the IG and TT fleet managers.
        start_virtual_display(f.display_port) # Calls the function to boot Xvfb and Fluxbox on the specific port for this fleet.
        f.force_release_lock() # Calls the function to destroy any lingering directory or file locks from a previous hard crash.
        f.load_accounts() # Calls the function to read the configuration JSON and populate the worker tracking dictionaries.
        threading.Thread(target=f.capture_loop, daemon=True).start() # Spawns a background thread running the continuous MJPEG screenshot capture loop.
        threading.Thread(target=f.watchdog_loop, daemon=True).start() # Spawns a background thread running the stale lock detector.
        threading.Thread(target=display_watchdog, args=(f.display_port,), daemon=True).start() # Spawns a background thread ensuring Xvfb hasn't been killed by Android OS.
        
    # 2. Start Flask in a Daemon Thread
    flask_thread = threading.Thread( # Creates a thread definition specifically to run the Flask web server.
        target=lambda: app.run(host="0.0.0.0", port=PORT, debug=False, use_reloader=False), # Defines the target function as an anonymous lambda running Flask bound to all network interfaces on port 5000.
        daemon=True # Sets daemon to True so this thread automatically dies when the main terminal UI exits.
    )
    flask_thread.start() # Starts the Flask web server in the background.
    
    # 3. Start Rich Terminal UI in Main Thread
    push_terminal_log("[bold green]✅ PWOLI v18.0 SYSTEM ONLINE - ACCESS PORTS:[/]") # Pushes a startup message to the log queue.
    push_terminal_log(f"🌍 [bold cyan]GLOBAL[/] : Tunnel active.") # Pushes a message about the cloudflare tunnel.
    push_terminal_log(f"🏠 [bold cyan]LOCAL[/]  : http://localhost:{PORT}") # Pushes a message containing the local network address.
    push_terminal_log("[dim gray]" + "-"*60 + "[/]") # Pushes a visual separator line.
    
    try: # Starts a try block to wrap the main application loop, allowing us to catch CTRL+C.
        with Live(generate_tui(), refresh_per_second=10, screen=True) as live: # Initializes the Rich Live context manager, passing in the initial layout and telling it to redraw 10 times a second on a dedicated alternate terminal screen.
            while True: # Starts an infinite loop to keep the main thread alive.
                live.update(generate_tui()) # Continually generates a fresh UI layout and pushes it to the terminal renderer.
                time.sleep(0.1) # Sleeps for 100 milliseconds to match the 10 frames-per-second target, saving CPU.
    except KeyboardInterrupt: # Catches the specific exception thrown when the user hits CTRL+C in the terminal.
        print("\n[!] Shutting down processes...") # Prints a standard system print message outside the UI.
        for p, f in fleets.items(): # Loops over both fleets one final time.
            f.force_release_lock() # Obliterates the queue lock files so the system starts clean next boot.
            os.system(f"pkill -9 -f 'pwoli_profiles' 2>/dev/null") # Forcefully hunts down and slaughters any orphaned Chrome processes belonging to either fleet.
        print("[✓] Shutdown complete.") # Confirms exit.
        os._exit(0) # Uses low-level OS exit to violently terminate the entire Python process tree immediately, bypassing normal garbage collection to ensure a fast, clean quit.