
import os # Imports the 'os' module to interact with the operating system (e.g., file paths, directories, environment variables).
import sys # Imports the 'sys' module to access system-specific parameters and command-line arguments.
import time # Imports the 'time' module to handle time-related tasks, like sleeping/pausing execution.
import json # Imports the 'json' module to read and write configuration files and local JSON databases.
import shutil # Imports the 'shutil' module for high-level file operations like copying or removing directory trees.
import random # Imports the 'random' module to generate random delays and select random targets, mimicking human behavior.
import requests # Imports the 'requests' module to make HTTP requests (e.g., downloading images/videos or querying the TMDB API).
import datetime # Imports the 'datetime' module to track start times, calculate uptimes, and format log timestamps.
import threading # Imports the 'threading' module to run multiple TikTok accounts concurrently in the background.
import tempfile # Imports the 'tempfile' module to locate the OS temporary directory for storing Chrome profiles.
import re # Imports the 're' module for Regular Expressions, used here to parse text, URLs, and clean up AI responses.
import subprocess # Imports the 'subprocess' module to spawn external programs like FFmpeg or to run OS kill commands.
import fcntl # Imports the 'fcntl' module for OS-level atomic file locking. Crucial for managing the single-display Chrome queue safely.
from typing import Optional, List, Set # Imports type hinting tools to make the code more readable and self-documenting.

from google import genai # Imports the official Google GenAI SDK to interact with the Gemini API for caption generation.
from google.genai import types # Imports type definitions for configuring the Gemini API request (e.g., temperature, thinking level).
from tqdm import tqdm # Imports the 'tqdm' module to display progress bars in the terminal during AI processing waits.
import yt_dlp # Imports the 'yt-dlp' module, a powerful video downloader used here to bypass TikTok's basic download protections.
import pyperclip # Imports the 'pyperclip' module to interact with the system clipboard (used as a fallback for pasting text into TikTok).

from selenium import webdriver # Imports the main Selenium webdriver module to automate and control the Chrome browser.
from selenium.webdriver.chrome.service import Service # Imports the Service class to manage the Chromedriver executable process.
from selenium.webdriver.chrome.options import Options # Imports the Options class to configure Chrome startup flags (like headless mode, user agents).
from selenium.webdriver.common.by import By # Imports the 'By' class to specify how to locate elements on a webpage (e.g., By.XPATH).
from selenium.webdriver.common.keys import Keys # Imports the 'Keys' class to simulate keyboard inputs like ENTER, SPACE, or modifiers like CTRL.
from selenium.webdriver.common.action_chains import ActionChains # Imports ActionChains to string together complex mouse movements and keyboard shortcuts.
from selenium.webdriver.support.ui import WebDriverWait # Imports WebDriverWait to pause script execution until a specific condition is met in the browser DOM.
from selenium.webdriver.support import expected_conditions as EC # Imports common expected conditions (like waiting for an element to become clickable or visible).
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException # Imports specific Selenium errors so the script can catch and handle them gracefully without crashing.

# --- FFMPEG TERMUX PATH FIX ---
TERMUX_FFMPEG = "/data/data/com.termux/files/usr/bin/ffmpeg" # Defines the absolute path to the FFmpeg executable specifically for Termux (Android).
TERMUX_FFPROBE = "/data/data/com.termux/files/usr/bin/ffprobe" # Defines the absolute path to the FFprobe executable specifically for Termux.

FFMPEG_BIN = TERMUX_FFMPEG if os.path.exists(TERMUX_FFMPEG) else (shutil.which('ffmpeg') or 'ffmpeg') # Uses the Termux path if it exists, otherwise asks the OS where FFmpeg is installed globally.
FFPROBE_BIN = TERMUX_FFPROBE if os.path.exists(TERMUX_FFPROBE) else (shutil.which('ffprobe') or 'ffprobe') # Uses the Termux path if it exists, otherwise asks the OS where FFprobe is installed globally.

# --- LOGGING SETUP ---
class Logger: # Defines a custom Logger class to format console output beautifully with colors and icons for readability.
    RESET = "\033[0m" # ANSI escape code to reset terminal formatting back to the default color.
    CYAN = "\033[96m" # ANSI escape code for bright cyan text.
    GREEN = "\033[92m" # ANSI escape code for bright green text.
    YELLOW = "\033[93m" # ANSI escape code for bright yellow text.
    RED = "\033[91m" # ANSI escape code for bright red text.
    GRAY = "\033[90m" # ANSI escape code for dark gray text.
    WHITE = "\033[97m" # ANSI escape code for bright white text.
    MAGENTA = "\033[95m" # ANSI escape code for bright magenta text.
    BLUE = "\033[94m" # ANSI escape code for bright blue text.
    BOLD = "\033[1m" # ANSI escape code to make text bold.
    DIM = "\033[2m" # ANSI escape code to make text dim/faded.
    
    ICON_INFO = "ℹ" # Unicode icon representing general information logs.
    ICON_SUCCESS = "✓" # Unicode icon representing a successful operation or action.
    ICON_WARN = "⚠" # Unicode icon representing a warning or non-critical issue.
    ICON_ERROR = "✗" # Unicode icon representing a critical failure or crash.
    ICON_DEBUG = "⚙" # Unicode icon representing debug/background engine operations.
    ICON_ROCKET = "🚀" # Unicode icon representing the start of a major new script phase.
    
    _stats = { # A private class dictionary to keep track of running statistics for the current bot session.
        "reels_processed": 0, # Integer tracking how many total TikTok videos have been downloaded/processed.
        "uploads_success": 0, # Integer tracking successfully confirmed TikTok uploads.
        "uploads_failed": 0, # Integer tracking failed TikTok uploads.
        "start_time": None # Placeholder for the exact datetime when the script booted up.
    }
    
    @staticmethod # Decorator indicating this method doesn't rely on class or instance state variables.
    def _timestamp(): # Defines a helper method to generate a full date and time string.
        return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S") # Returns the current time formatted as Year-Month-Day Hour:Minute:Second.
    
    @staticmethod # Decorator indicating this method doesn't rely on class or instance state variables.
    def _short_time(): # Defines a helper method to generate just the time string for cleaner log lines.
        return datetime.datetime.now().strftime("%H:%M:%S") # Returns the current time formatted as Hour:Minute:Second.

    @classmethod # Decorator indicating this method works on the class itself, passing 'cls' instead of 'self'.
    def _format_account(cls, account): # Defines a helper method to format the account username string consistently.
        if account: # Checks if an account name was actually provided to the log function.
            return f"{cls.MAGENTA}@{account}{cls.RESET}" # Returns the account name wrapped in magenta color codes for visibility.
        return "" # Returns an empty string if no account name was given.

    @classmethod # Class method decorator.
    def info(cls, msg, account=None): # Defines the method to print general informational logs.
        acc = f" {cls._format_account(account)}" if account else "" # Formats the account string if one was provided.
        print(f"{cls.GRAY}[{cls._short_time()}]{cls.RESET} {cls.CYAN}{cls.ICON_INFO} INFO{cls.RESET}   {acc} {cls.WHITE}{msg}{cls.RESET}", flush=True) # Assembles the colored string, prints it, and forces a buffer flush to instantly show up in the dashboard.

    @classmethod # Class method decorator.
    def success(cls, msg, account=None): # Defines the method to print success logs.
        acc = f" {cls._format_account(account)}" if account else "" # Formats the account string.
        print(f"{cls.GRAY}[{cls._short_time()}]{cls.RESET} {cls.GREEN}{cls.ICON_SUCCESS} OK{cls.RESET}     {acc} {cls.GREEN}{msg}{cls.RESET}", flush=True) # Assembles and prints the green success message with an instant buffer flush.

    @classmethod # Class method decorator.
    def warning(cls, msg, account=None): # Defines the method to print warning logs.
        acc = f" {cls._format_account(account)}" if account else "" # Formats the account string.
        print(f"{cls.GRAY}[{cls._short_time()}]{cls.RESET} {cls.YELLOW}{cls.ICON_WARN} WARN{cls.RESET}   {acc} {cls.YELLOW}{msg}{cls.RESET}", flush=True) # Assembles and prints the yellow warning message with an instant buffer flush.

    @classmethod # Class method decorator.
    def error(cls, msg, account=None): # Defines the method to print error logs.
        acc = f" {cls._format_account(account)}" if account else "" # Formats the account string.
        print(f"{cls.GRAY}[{cls._short_time()}]{cls.RESET} {cls.RED}{cls.ICON_ERROR} ERROR{cls.RESET}  {acc} {cls.RED}{msg}{cls.RESET}", flush=True) # Assembles and prints the red error message with an instant buffer flush.
    
    @classmethod # Class method decorator.
    def debug(cls, msg, account=None): # Defines the method to print debug logs (less critical background info).
        acc = f" {cls._format_account(account)}" if account else "" # Formats the account string.
        print(f"{cls.GRAY}[{cls._short_time()}] {cls.ICON_DEBUG} DEBUG  {acc} {msg}{cls.RESET}", flush=True) # Assembles and prints the gray debug message with an instant buffer flush.

    @classmethod # Class method decorator.
    def section(cls, title): # Defines a method to print large separator banners for different phases of the script.
        width = 50 # Sets the width of the separator line in characters.
        print(f"\n{cls.CYAN}{'─' * width}{cls.RESET}", flush=True) # Prints the top horizontal line.
        print(f"{cls.CYAN}{cls.BOLD}  {cls.ICON_ROCKET} {title.upper()}{cls.RESET}", flush=True) # Prints the uppercase title with a rocket icon.
        print(f"{cls.CYAN}{'─' * width}{cls.RESET}", flush=True) # Prints the bottom horizontal line.

    @classmethod # Class method decorator.
    def banner(cls): # Defines a method to print the massive startup ASCII art banner for the TikTok module.
        cls._stats["start_time"] = datetime.datetime.now() # Records the exact startup time into the stats dictionary.
        print(f"\n{cls.CYAN}{cls.BOLD}", flush=True) # Starts formatting with bright bold cyan.
        # Prints the hardcoded ASCII art text logo specifically for the TikTok Automation Bot.
        print(r"""
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║   ████████╗██╗██╗  ██╗████████╗ ██████╗ ██╗  ██╗              ║
    ║   ╚══██╔══╝██║██║ ██╔╝╚══██╔══╝██╔═══██╗██║ ██╔╝              ║
    ║      ██║   ██║█████╔╝    ██║   ██║   ██║█████╔╝               ║
    ║      ██║   ██║██╔═██╗    ██║   ██║   ██║██╔═██╗               ║
    ║      ██║   ██║██║  ██╗   ██║   ╚██████╔╝██║  ██╗              ║
    ║      ╚═╝   ╚═╝╚═╝  ╚═╝   ╚═╝    ╚═════╝ ╚═╝  ╚═╝              ║
    ║                                                               ║
    ╠═══════════════════════════════════════════════════════════════╣
    ║  🎬 TIKTOK AUTOMATION BOT     │  v18.0 DUAL-CORE FIX          ║
    ║  🔗 moviefarming.com          │  Multi-Source Scraper         ║
    ╚═══════════════════════════════════════════════════════════════╝
        """, flush=True)
        print(f"{cls.RESET}", flush=True) # Resets the terminal formatting after the logo.
        print(f"  {cls.GRAY}Started at: {cls._timestamp()}{cls.RESET}", flush=True) # Prints the startup timestamp underneath the logo.
        print(f"  {cls.GRAY}{'─' * 50}{cls.RESET}\n", flush=True) # Prints a small divider line before the actual logs begin.

logger = Logger() # Instantiates the Logger class so it can be called throughout the script using 'logger.info', etc.

DRIVER_LOCK = threading.Lock() # Creates a standard thread lock used specifically when initializing the Chrome driver to prevent simultaneous I/O clashes among threads.

# Hardcodes the default Gemini API key directly into the OS environment variables for fallback safety.
os.environ['GEMINI_API_KEY'] = "AIzaSyAuOfDXxSPuyjTp2omXyt51JiZg2u4xc6I"
# Fetches the GEMINI API key from the environment variables into a Python variable for use by the SDK.
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=GEMINI_API_KEY) # Initializes the official Google GenAI client object with the provided key.

# --- DUAL-ECOSYSTEM DIRECTORY STRUCTURE PATHS ---
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__)) # Calculates the absolute directory path where this bot.py script is located (bots/tiktok).
# BUG FIX: Explicitly point to the local "data" directory inside the "tiktok" folder to perfectly align with dashboard.py expectations.
ACCOUNTS_DATA_DIR = os.path.join(SCRIPT_DIR, "data") 
PROMOTION_IMAGES_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "../../promotion_images")) # Constructs the path relative to the root project folder for shared promo images.
SELECTORS_FILE = os.path.join(SCRIPT_DIR, "selectors.json") # Constructs the path to the TikTok-specific JSON file containing website DOM selector XPaths.
CONFIG_FILE = os.path.join(SCRIPT_DIR, "config.json") # Constructs the path to the TikTok-specific configuration file.

def setup_account_env(username): # Defines a function to create all necessary folders and files for a specific TikTok account.
    # Ensure the root data directory exists
    os.makedirs(ACCOUNTS_DATA_DIR, exist_ok=True) # Creates the 'data' directory if it doesn't already exist.
    
    base_dir = os.path.join(ACCOUNTS_DATA_DIR, username) # Constructs the path to the specific user's folder inside the data directory.
    reels_dir = os.path.join(base_dir, "reels") # Constructs the path to where downloaded TikToks will be stored for this user.
    
    os.makedirs(reels_dir, exist_ok=True) # Physically creates the reels directory on the hard drive if it doesn't exist.
    
    linux_tmp = tempfile.gettempdir() # Asks the OS for the standard temporary directory path (e.g., /tmp on Linux).
    profile_path = os.path.join(linux_tmp, "pwoli_profiles_tt", f"session_{username}") # Constructs a path to store the Chrome browser profile inside the temporary directory (isolated for TikTok).
    os.makedirs(profile_path, exist_ok=True) # Creates the profile directory so Chrome has a place to save caching/cookies securely.
    
    paths = { # Creates a dictionary containing all the calculated paths for easy access later in the script.
        "base_dir": base_dir, # The user's root data folder.
        "reels_dir": reels_dir, # The user's video storage folder.
        "ledger_file": os.path.join(base_dir, "processed_reels.json"), # The path to the JSON file tracking which TikToks have already been posted.
        "checkpoint_file": os.path.join(base_dir, "checkpoint.json"), # The path to the file tracking the last specific ID processed in case of crash.
        "cookies_file": os.path.join(base_dir, "cookies.txt"), # The path to the file where yt-dlp saves browser cookies for downloading.
        "profile_path": profile_path # The path to the Chrome profile.
    }
    return paths # Returns the completed dictionary of paths to the caller.

SELECTORS = {} # Initializes an empty dictionary to hold the loaded UI selectors.
if os.path.exists(SELECTORS_FILE): # Checks if the TikTok selector JSON file exists on the hard drive.
    try: # Starts a try block to safely read and parse the file.
        with open(SELECTORS_FILE, 'r') as f: # Opens the selector file in read mode.
            SELECTORS = json.load(f) # Parses the JSON text into the SELECTORS dictionary.
        logger.info(f"Loaded selectors from config: {SELECTORS_FILE}") # Logs a success message indicating selectors are loaded.
    except Exception as e: # Catches any errors during JSON parsing or file reading.
        logger.error(f"Error loading selectors: {e}") # Logs an error message if loading fails.

TMDB_API_KEY = "9b92d50baa23664db9f1455d0bbc74fc" # Hardcoded API key for The Movie Database (TMDB).
TMDB_BASE = "https://api.themoviedb.org/3" # Base URL for TMDB API requests.

def is_global_interaction_active(): # Defines a function to check if ANY account is currently being controlled manually by a human via the dashboard.
    """Checks if ANY account currently has a user interacting with it.""" # Docstring explaining the function.
    try: # Try block to catch filesystem errors safely.
        if not os.path.exists(ACCOUNTS_DATA_DIR): # Checks if the master data directory doesn't exist.
            return False # Return False if no data directory exists yet.
        for d in os.listdir(ACCOUNTS_DATA_DIR): # Loops through every folder inside the data directory (one per account).
            flag = os.path.join(ACCOUNTS_DATA_DIR, d, "interaction.flag") # Constructs the path to check for an interaction flag file.
            if os.path.exists(flag): # Checks if the interaction flag file exists for this specific account.
                return True # If any account has the flag, return True globally.
    except Exception:  # Catch filesystem errors.
        pass # Ignore.
    return False # If no flags were found anywhere, return False.

def is_interacting(account_name): # Defines a function to check if a specific account is being controlled manually.
    """Checks if the specific account is currently under manual human control.""" # Docstring.
    if not account_name: return False # Guard clause: if no account name is provided, return False.
    flag_path = os.path.join(ACCOUNTS_DATA_DIR, account_name, "interaction.flag") # Constructs path to the flag.
    if os.path.exists(flag_path): # Checks if the flag exists on disk.
        try: # Try block for safe reading.
            with open(flag_path, 'r') as f: # Opens the flag file in read mode.
                last_click = float(f.read().strip()) # Reads the file, removes whitespace, and converts the text into a float representing a UNIX timestamp.
            if time.time() - last_click < 90: # Checks if the timestamp is less than 90 seconds old (the dashboard updates it every time the user clicks).
                return True # Return True, indicating the human is actively engaged.
        except: pass # Ignore read errors.
    return False # Default to False.

def check_interaction_pause(account_name): # Defines a function that pauses the script's execution continuously while the user is manually interacting.
    """Seamless rolling 90s timer. Keeps browser alive and pauses AI while user interacts.""" # Docstring.
    if not account_name: # Guard clause.
        return # Exit.
        
    flag_path = os.path.join(ACCOUNTS_DATA_DIR, account_name, "interaction.flag") # Path to flag.
    
    first_pause_msg = True # Boolean tracker to ensure we only print the "Paused" warning once to the terminal.
    while True: # Infinite loop that runs until interaction ceases.
        if os.path.exists(flag_path): # Checks if the flag exists.
            try: # Try block for safe reading.
                with open(flag_path, 'r') as f: # Opens the flag file.
                    last_click = float(f.read().strip()) # Reads the last interaction timestamp.
                
                remaining = 90 - (time.time() - last_click) # Calculates how many seconds are left in the 90-second idle timer (TikTok uses 90s to account for longer manual workflows).
                
                if remaining > 0: # If there is still time remaining (user is still active)...
                    if first_pause_msg: # If we haven't printed the warning yet...
                        logger.warning(f"⚡ MANUAL TAKEOVER ACTIVE! Pausing AI. Browser kept alive...", account=account_name) # Print warning.
                        first_pause_msg = False # Flip the tracker so we don't spam the terminal.
                    time.sleep(1)  # Sleep for 1 second, then restart the loop to check the timer again.
                    continue # Loop back to the top.
                else: # If the timer expired (user hasn't clicked in 90 seconds)...
                    os.remove(flag_path) # Delete the flag file.
                    logger.success("Manual takeover ended (90s idle). AI resuming...", account=account_name) # Log that automation is taking back control.
            except Exception: # Catch read/delete errors.
                pass # Ignore.
        break # If the flag file doesn't exist (or the timer expired), break out of the infinite loop and let the script continue.

def dyn_sleep(base_seconds, account=None): # Defines a function to sleep for a somewhat randomized amount of time, preventing rigid bot-like behavior.
    delay = random.uniform(base_seconds * 0.8, base_seconds * 1.2) # Calculates a random float between 80% and 120% of the requested base time.
    end_time = time.time() + delay # Calculates the UNIX timestamp when the sleep should finish.
    while time.time() < end_time: # Loops continuously until the current time surpasses the end time.
        if is_interacting(account): # During the sleep, constantly checks if a human started clicking.
            pause_start = time.time() # Records exactly when the pause started.
            check_interaction_pause(account) # Calls the pause loop, freezing the thread here until the human finishes.
            end_time += (time.time() - pause_start) # After the human finishes, extends the original sleep deadline by the exact amount of time the script was paused, so the bot still waits the appropriate amount of time.
        time.sleep(0.5) # Sleeps in tiny 0.5-second chunks so it can react to human interaction almost instantly.

def wait_for_element(driver, selector_list, timeout=10, clickable=False): # Defines a custom fault-tolerant wait loop that handles human interruptions.
    """Custom fault-tolerant wait loop that respects human interaction pauses.""" # Docstring.
    if not isinstance(selector_list, list): # Checks if the provided selector is a single string instead of a list.
        selector_list = [selector_list] # Wraps the single string in a list so the loop code below works uniformly.
        
    account_name = getattr(driver, 'account_name', None) # Grabs the account name from the driver object.
    
    start_time = time.time() # Records the start time of the wait loop.
    while (time.time() - start_time) < timeout: # Loops until the elapsed time exceeds the specified timeout threshold.
        # If human interacts, freeze the timeout and wait for them to finish
        if is_interacting(account_name): # Checks if human is driving.
            check_interaction_pause(account_name) # Blocks thread until human finishes.
            start_time = time.time() # Resets the timeout clock entirely after the human finishes, giving the bot a fresh start.
            
        for sel in selector_list: # Loops through every selector provided in the list (primary, then fallbacks).
            if not sel: continue # Skips empty selectors.
            try: # Try block to attempt finding the element.
                el = driver.find_element(By.XPATH, sel) # Asks Selenium to find the element immediately.
                if clickable: # Checks if the caller specifically needs the element to be interactive.
                    if el.is_displayed() and el.is_enabled(): # Verifies the element is visible on screen and not grayed out.
                        return el # Returns the element.
                else: # If interactivity isn't required...
                    return el # Return the element.
            except Exception: # If the element wasn't found or was stale...
                pass # Ignore and try the next fallback selector.
        time.sleep(0.5) # Sleeps 0.5s before trying the entire list of selectors again.
        
    raise TimeoutException(f"Element not found using fallbacks: {selector_list}") # If the loop finishes the full timeout duration and nothing worked, raise a critical Exception.

def find_elements(context, selector_list): # Defines a non-blocking function to instantly check if an array of elements exist on the page right now.
    """Iterates through an array of XPaths and returns a list of elements if found.""" # Docstring.
    if not isinstance(selector_list, list): # Checks if input is single string.
        selector_list = [selector_list] # Converts to list.
        
    for sel in selector_list: # Loops through selectors.
        if not sel:  # Skips empty.
            continue
        try: # Try block.
            elements = context.find_elements(By.XPATH, sel) # Asks Selenium to find ALL matching elements instantly.
            if elements: # If list is not empty...
                return elements # Return the list.
        except Exception: # Catch errors.
            continue # Try next selector.
            
    return [] # Return empty list if nothing found.

class ChromeEngineLock: # Defines the class responsible for OS-level atomic file locking to manage the single-display Chrome queue.
    def __init__(self, username): # Initialization method called when the lock is created.
        # BUG FIX: Ensure directory exists, and strictly map to the exact folder dashboard.py looks at.
        os.makedirs(ACCOUNTS_DATA_DIR, exist_ok=True) # Ensures the data directory exists.
        self.lock_file_path = os.path.join(ACCOUNTS_DATA_DIR, "engine.lock") # Defines path to the physical lock file.
        self.owner_file_path = os.path.join(ACCOUNTS_DATA_DIR, "engine_owner.txt") # Defines path to the text file indicating the current owner.
        self.username = username # Stores the requesting user's name.
        self.fd = None # Initializes the file descriptor variable.

    def __enter__(self): # Method called when entering a 'with' context block.
        logger.info("Awaiting Chrome Engine availability (Global OS Queue)...", account=self.username) # Logs intent to wait for the lock.
        
        if not os.path.exists(self.lock_file_path): # Checks if the lock file exists.
            try:  # Try block.
                open(self.lock_file_path, 'a').close() # Creates the file safely without overwriting.
            except Exception:  # Catch errors.
                pass # Ignore.
            
        self.fd = open(self.lock_file_path, 'w') # Opens the file descriptor in write mode.
        
        while True: # Infinite loop to wait for the lock.
            while is_global_interaction_active(): # Checks if a human is driving the dashboard right now.
                time.sleep(2) # Sleeps to avoid stealing focus from the human.
                
            try: # Try block for OS-level locking.
                fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB) # ATOMIC OS-LEVEL LOCK: Asks the Linux kernel to lock this file exclusively. If it's already locked, throws a BlockingIOError instantly.
                
                if is_global_interaction_active(): # Double-check for human interaction immediately after grabbing the lock.
                    fcntl.flock(self.fd, fcntl.LOCK_UN) # If a human started clicking, unlock the file immediately.
                    time.sleep(2) # Wait.
                    continue # Loop back to the top.
                    
                with open(self.owner_file_path, "w") as f:  # Open the owner text file.
                    f.write(self.username) # Write this bot's username so the Dashboard knows who is running.
                
                try: # Try block to clean up any zombie browsers.
                    subprocess.run(["pkill", "-9", "-f", "chrome"], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL) # Force kill Chrome.
                    subprocess.run(["pkill", "-9", "-f", "chromedriver"], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL) # Force kill Chromedriver.
                except Exception: # Catch errors.
                    pass # Ignore.

                logger.success("Chrome Engine exclusively locked for this node.", account=self.username) # Log success.
                return self # Return the lock instance to allow the bot to proceed.
                
            except (BlockingIOError, OSError): # If the OS says the file is already locked by another Python process...
                time.sleep(4) # Wait 4 seconds and try again.
                
    def __exit__(self, exc_type, exc_val, exc_tb): # Method called when exiting the 'with' context block.
        try: # Try block.
            subprocess.run(["pkill", "-9", "-f", "chrome"], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL) # Kill Chrome to free RAM.
            subprocess.run(["pkill", "-9", "-f", "chromedriver"], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL) # Kill Chromedriver.
        except Exception: # Catch errors.
            pass # Ignore.
            
        if self.fd: # Checks if the file descriptor is open.
            try: # Try block.
                if os.path.exists(self.owner_file_path): # Checks if the owner file exists.
                    with open(self.owner_file_path, 'r') as f: # Reads it.
                        owner = f.read().strip() # Extracts name.
                    if owner == self.username: # If we are the owner...
                        os.remove(self.owner_file_path) # Delete the owner file.
                
                fcntl.flock(self.fd, fcntl.LOCK_UN) # Tells the Linux kernel to unlock the file descriptor.
                self.fd.close() # Closes the file descriptor.
                logger.info("Chrome Engine released for next node in queue.", account=self.username) # Log release.
            except Exception: # Catch errors.
                pass # Ignore.

def pause_for_error_resolution(account_name): # Defines a function to freeze the bot if a critical error occurs.
    flag_path = os.path.join(ACCOUNTS_DATA_DIR, account_name, "interaction.flag") # Path to interaction flag.
    
    if os.path.exists(flag_path): # Checks if human caused the error by intervening.
        logger.warning("Error triggered during Manual Takeover. Keeping browser alive until you finish.", account=account_name) # Warn.
        check_interaction_pause(account_name) # Pause and wait for human to finish.
        logger.info("Manual task complete. Resetting worker state...", account=account_name) # Log resume.
        return # Exit to retry.

    logger.error(f"🚨 CRITICAL ERROR PAUSE! Fix the issue in the Live Preview tab, then click 'Resume' in Dashboard.", account=account_name) # Log loud error requiring human help.
    
    resume_flag = os.path.join(ACCOUNTS_DATA_DIR, account_name, "resume.flag") # Path to resume flag.
    status_path = os.path.join(ACCOUNTS_DATA_DIR, account_name, "status.txt") # Path to status file.
    
    try: # Try block.
        with open(status_path, "w") as f: # Open status file.
            f.write("ERROR_PAUSED") # Write string to turn UI red.
    except Exception: # Catch errors.
        pass # Ignore.
    
    while True: # Infinite freeze loop.
        if os.path.exists(flag_path): # If user clicks in dashboard...
            check_interaction_pause(account_name) # Pause for them.
            
        if os.path.exists(resume_flag): # If user clicks 'Resume' button...
            try: # Try block.
                os.remove(resume_flag) # Delete resume flag.
            except Exception: # Catch.
                pass # Ignore.
            try: # Try block.
                os.remove(status_path) # Delete error status.
            except Exception: # Catch.
                pass # Ignore.
            logger.success("Resume signal received! Re-entering queue...", account=account_name) # Log resume.
            break # Break out of infinite loop.
        time.sleep(2) # Sleep 2s to save CPU while waiting.

def pause_for_challenge(account_name): # Defines a specific pause function for handling TikTok Captchas.
    logger.warning(f"🚨 TIKTOK CAPTCHA DETECTED! Pausing automation. Solve the Captcha in the Live Preview tab, then click 'Resume' in Dashboard.", account=account_name) # Log captcha alert.
    flag_path = os.path.join(ACCOUNTS_DATA_DIR, account_name, "challenge.flag") # Path to the specific captcha flag that turns the UI yellow.
    resume_flag = os.path.join(ACCOUNTS_DATA_DIR, account_name, "resume.flag") # Path to resume flag.
    
    try: # Try block.
        with open(flag_path, "w") as f: # Open challenge flag.
            f.write(str(time.time())) # Write timestamp.
    except Exception: # Catch errors.
        pass # Ignore.

    while True: # Infinite freeze loop.
        # Check if user is actively clicking
        interact_path = os.path.join(ACCOUNTS_DATA_DIR, account_name, "interaction.flag") # Path to interaction flag.
        if os.path.exists(interact_path): # If human is solving the captcha...
            check_interaction_pause(account_name) # Let them work.
            
        if os.path.exists(resume_flag): # If they clicked resume...
            try: os.remove(resume_flag) # Delete resume flag.
            except: pass # Ignore errors.
            try: os.remove(flag_path) # Delete captcha flag to restore UI color.
            except: pass # Ignore errors.
            logger.success("Resume signal received! Resuming execution...", account=account_name) # Log resume.
            break # Break loop.
        time.sleep(2) # Sleep 2s.

def smart_sleep(seconds, account_name): # Defines a custom sleep function used between processing rounds.
    logger.info(f"RAM SAVED. Safely sleeping for {int(seconds)}s. (Click 'Deploy' or 'Force' to override)", account=account_name) # Log duration.
    flag_file = os.path.join(ACCOUNTS_DATA_DIR, account_name, "force_run.flag") # Path to the specific "Force Wake" flag.
    
    for _ in range(int(seconds)): # Loop sequentially for every second.
        if os.path.exists(flag_file): # Check if the wake flag exists.
            try: # Try block.
                os.remove(flag_file) # Delete the wake flag to acknowledge it.
            except Exception: # Catch errors.
                pass # Ignore.
            logger.warning("⚡ MANUAL OVERRIDE DETECTED! Waking up immediately...", account=account_name) # Log interruption.
            break # Break sleep loop immediately.
        time.sleep(1) # Sleep exactly 1 second.

def slugify(text): # Defines a helper function to convert standard text into a URL-friendly "slug".
    text = text.lower().strip() # Converts to lowercase and strips whitespace.
    text = re.sub(r'[^a-z0-9]+', '-', text) # Replaces non-alphanumeric characters with hyphens.
    text = re.sub(r'-+', '-', text).strip('-') # Consolidates multiple hyphens and strips ends.
    return text # Returns clean slug.

def search_tmdb_movie(title): # Defines a function to query TMDB API for movie/show IDs.
    if not title or title.strip().lower() in ('unknown', 'n/a', ''): # Guard clause for empty/invalid titles.
        return None, None, None # Return empty values.
    try: # Try block for network requests.
        url = f"{TMDB_BASE}/search/movie?api_key={TMDB_API_KEY}&query={requests.utils.quote(title)}&page=1" # Formats movie search URL.
        resp = requests.get(url, timeout=8) # Makes GET request with 8s timeout.
        if resp.status_code == 200: # Checks success.
            results = resp.json().get('results',[]) # Parses 'results' array.
            if results: # If matches found...
                top = results[0] # Grab top result.
                tmdb_id = top.get('id') # Extract ID.
                raw_title = top.get('title') or title # Extract title.
                slug = slugify(raw_title) + '-watch-online-free' # Generate SEO slug.
                return 'movie', slug, tmdb_id # Return tuple.
                
        url = f"{TMDB_BASE}/search/tv?api_key={TMDB_API_KEY}&query={requests.utils.quote(title)}&page=1" # Fallback formatting for TV search.
        resp = requests.get(url, timeout=8) # Make request.
        if resp.status_code == 200: # Check success.
            results = resp.json().get('results',[]) # Parse array.
            if results: # If matches found...
                top = results[0] # Grab top result.
                tmdb_id = top.get('id') # Extract ID.
                raw_title = top.get('name') or title # Extract name.
                slug = slugify(raw_title) + '-watch-online-free' # Generate SEO slug.
                return 'tv', slug, tmdb_id # Return tuple.
    except Exception as e: # Catch network/parsing errors.
        logger.warning(f"TMDB search failed for '{title}': {e}") # Log warning.
    return None, None, None # Return empty values on failure.

def build_moviefarming_url(title): # Defines a function to construct the final promotional URL.
    media_type, slug, tmdb_id = search_tmdb_movie(title) # Calls TMDB search helper.
    if media_type and slug and tmdb_id: # If all data found...
        return f"https://moviefarming.com/{media_type}/{slug}/{tmdb_id}" # Construct specific deep-link URL.
    return "https://moviefarming.com" # Fallback to homepage URL.

def wait_for_files_active(files): # Defines a function that pauses execution while Google's servers process a video file.
    logger.info("Waiting for video processing on Google Servers...") # Log wait start.
    for file_info in files: # Loop through uploaded files.
        file_name = file_info.name # Extract Google filename.
        file = client.files.get(name=file_name) # Query Gemini API for current state.
        wait_time = random.uniform(8, 15) # Calculate base wait time for progress bar.
        with tqdm(total=wait_time, unit="s", desc="AI Processing", bar_format="{desc}:{percentage:3.0f}%|{bar}| {n_fmt}/{total_fmt}[{elapsed}<{remaining}]") as progress_bar: # Init progress bar.
            while file.state.name == "PROCESSING": # Loop while state is processing.
                time.sleep(2) # Sleep 2s.
                progress_bar.update(2) # Advance visual bar.
                file = client.files.get(name=file_name) # Re-query state.
            if file.state.name != "ACTIVE": # Check if final state is NOT active.
                raise Exception(f"File {file.name} failed to process: {file.state.name}") # Throw error if processing failed.
    logger.success("...Video fully digested by AI.") # Log success.

def generate_caption(video_path, custom_prompt=None, username=None, use_thinking=True): # Defines the massive AI caption generation function.
    logger.info(f"Generating caption with Gemini 3.1 Flash-Lite (Thinking: {'ON' if use_thinking else 'OFF'})...", account=username) # Log generation start, including whether the deep-thinking engine is enabled.
    
    uploaded_files = [] # Initialize tracking list for cleanup.
    
    try: # Try block for AI logic.
        logger.info(f"Uploading entire video {os.path.basename(video_path)} directly to Gemini API...", account=username) # Log upload.
        video_file = client.files.upload(file=video_path) # Uploads physical video to Google.
        uploaded_files.append(video_file) # Tracks file object.
        
        wait_for_files_active(uploaded_files) # Freezes thread until Google digests the video.

        default_prompt = """
You are a Viral Growth Manipulator for MovieFarming — a hidden, decentralized 4K streaming archive that mainstream platforms are actively trying to delete from the internet.
Your job: EXPLOIT human psychology to force a click to moviefarming.com.

PSYCHOLOGICAL WEAPONS:
1. THE LOOPHOLE (Reactance): Frame the site as a "shadowbanned loophole." Use words like "illegal," "hidden," "before it's gone," "they're trying to patch this."
2. ZEIGARNIK EFFECT (The Gap): State the intense conflict in the scene, then CUT it off. Refuse to tell them what happens next. Make the outcome the "reward" for clicking.
3. TRIBALISM (Elite vs. Sheep): People paying for Netflix/Prime are "sheep" or "victims." MovieFarming users are "insiders" who have escaped the system.
4. LOSS AVERSION: Every second they watch ads or pay for subs, they are LOSING life and money. movieFarming is the gain.

STRUCTURE:[LINE 1]: THE CURIOSITY VOID — 3-6 words that punch the viewer in the gut. Reference the tension, but don't resolve it. (e.g., "the silence after he did it... 💀")[LINE 2]: blank line[LINE 3]: THE EXPOSE — Reveal the "secret" source. Use unhinged/conspiratorial tone. Mention "MovieFarming" or "The Archive."[LINE 4]: THE SEARCH CTA — "Search 'MovieFarming' on Google if the link is banned. No ads, No signup, 100% Free."[LINE 5]: Movie:[Name] ([Year])[LINE 6]: Hashtags (max 6, high velocity)

MOVIE TITLE FORMAT (CRITICAL):
On the LAST LINE, write exactly: MOVIE_TITLE:[The movie name]

RULES:
- SOUND LIKE A HUMAN texting a group chat at 3 AM. No grammar perfection. Use slang like "bro," "fr," "nah," "actually."
- AVOID BOT WORDS: "Discover," "Unlock," "Cinematic," "Experience," "Masterpiece." If you use these, you fail.
- USE UNICODE EMOJIS SPARINGLY: 💀 🔥 😱 🤫  🎬 ⬇️
- Max 2200 chars.
""" # Massive string containing the default psychological engineering prompt to trick Gemini.

        prompt_text = custom_prompt if custom_prompt else default_prompt # Uses custom prompt from config if provided, else defaults.
        
        enforced_prompt = f"""{prompt_text}

🛑 CRITICAL INSTRUCTION 🛑
You MUST output ONLY the final caption text. 
DO NOT output your thinking process.
DO NOT output labels like "Line 1:", "Debate Trap:", "Scene Story:", "Dots:", or "Tags:".
DO NOT use bullet points or asterisks for the lines.
Just output the raw text of the caption exactly as it should be pasted into TikTok.
The LAST LINE must still be exactly: MOVIE_TITLE:[exact movie name]
""" # Appends strict formatting rules to stop Gemini from outputting markdown lists or meta-commentary.
        
        thinking_config = types.ThinkingConfig(thinking_level="high") if use_thinking else None # Configures the optional deep-reasoning engine based on the config.json toggle.

        response = client.models.generate_content( # Calls the Gemini API.
            model="gemini-3.1-flash-lite", # Specifies the fast, multimodal 3.1 flash lite model.
            contents=[video_file, enforced_prompt], # Feeds both the video file object and the text instructions to the AI.
            config=types.GenerateContentConfig( # Sets up generation parameters.
                temperature=random.uniform(0.85, 1.2), # Adds slight randomness to generation to ensure diverse outputs.
                top_p=0.95, # Nucleus sampling.
                top_k=40, # Top-k sampling.
                max_output_tokens=1500, # Prevents runaway generation costs.
                response_mime_type="text/plain", # Requests plain text formatting.
                thinking_config=thinking_config # Injects the thinking configuration object created earlier.
            )
        )
        
        raw_response = response.text.strip() # Extracts and strips the raw text from the AI response.
        raw_response = re.sub(r'<\|channel>thought.*?<channel\|>', '', raw_response, flags=re.DOTALL).strip() # Uses regex to forcefully delete any hidden inner-monologue tags the AI might have accidentally leaked.
        
        logger.debug(f"Raw AI response (first 200 chars): {raw_response[:200]}", account=username) # Logs snippet for debugging.

        lines = raw_response.split("\n") # Splits string into array of lines.
        cleaned_lines = [] # Initializes empty list for clean lines.
        
        bad_starts = ( # Tuple of forbidden polite bot phrases and markdown labels.
            "okay", "here is", "here's", "sure,", "caption:", "certainly", "of course",
            "line 1", "line 2", "line 3", "line 4", "line 5", "line 6", "line 7", "line 8", "line 9", "line 10",
            "* line", "**line", "[line", "debate trap", "scene story", "dual cta", "invisible seo", "tags:",
            "movie:", "actors:", "plot context:", "a series of images", "paranoid gen z"
        )
        
        for line in lines: # Loops over AI output lines.
            original_clean = line.strip() # Strips whitespace.
            if not original_clean: # If blank line...
                cleaned_lines.append("") # Keep it to preserve pacing.
                continue
                
            l_lower = original_clean.lower().replace("*", "").strip() # Lowercase and remove asterisks for checking.
            
            if l_lower.startswith(bad_starts): # If line starts with forbidden phrase...
                continue # Delete the line.
                
            clean_line = re.sub(r'(?i)^(\*?\*?line\s*\d+.*?:|\*?\*?debate trap.*?:|\*?\*?scene story.*?:|\*?\*?dual cta.*?:|\*?\*?seo rant.*?:|\*?\*?tags.*?:)\s*\**', '', original_clean).strip() # Use Regex to aggressively scrub bolded markdown labels from the start of the line.
            
            if clean_line.startswith('"') and clean_line.endswith('"'): # If line is wrapped in quotes...
                clean_line = clean_line[1:-1].strip() # Slice quotes off.
                
            if clean_line: # If text remains...
                cleaned_lines.append(clean_line) # Append to clean list.
                
        final_caption = "\n".join(cleaned_lines).strip() # Rejoin array into final string.

        movie_title = None # Initialize title variable.
        match = re.search(r'MOVIE_TITLE:\s*(.+)', final_caption, re.IGNORECASE) # Regex to find title tag.
        if match: # If found...
            movie_title = match.group(1).strip() # Extract title.
            final_caption = re.sub(r'\nMOVIE_TITLE:\s*.+', '', final_caption).strip() # Delete tag line from final caption.
            logger.info(f"Extracted movie title: '{movie_title}'", account=username) # Log title.
        else: # If standard tag missing...
            match2 = re.search(r'Movie:\s*([^\n]+)', final_caption, re.IGNORECASE) # Regex fallback.
            if match2: # If fallback found...
                movie_title = match2.group(1).strip() # Extract.
                movie_title = re.sub(r'\s*\(\d{4}\)', '', movie_title).strip() # Strip year.
                logger.info(f"Extracted movie title (fallback): '{movie_title}'", account=username) # Log fallback.

        mf_url = None # Initialize URL.
        if movie_title: # If title exists...
            logger.info(f"Looking up '{movie_title}' on TMDB...", account=username) # Log search.
            mf_url = build_moviefarming_url(movie_title) # Build deep-link.
            logger.success(f"MovieFarming URL: {mf_url}", account=username) # Log link.
        else: # If title missing...
            logger.warning("Could not extract movie title from AI response. Using generic URL.", account=username) # Log warning.
            mf_url = "https://moviefarming.com" # Use generic.

        final_caption = re.sub(r'pwolimovies\.vercel\.app', mf_url, final_caption, flags=re.IGNORECASE) # Regex to replace old URLs with new one.
        final_caption = re.sub(r'pwolimovies\.com', mf_url, final_caption, flags=re.IGNORECASE) # Regex replace.
        
        if 'moviefarming.com' not in final_caption: # Safety check: If AI forgot link entirely...
            final_caption = final_caption.rstrip() + f"\n.\n🎬 Watch FREE in 4K → {mf_url}" # Forcefully append CTA and link.

        logger.success(f"Final caption ({len(final_caption)} chars): {final_caption[:120]}...", account=username) # Log success and preview.
        return final_caption # Return finalized string.

    except Exception as e: # Catch generation errors.
        logger.error(f"Caption generation failed: {e}", account=username) # Log error.
        fallback = ( # Define pre-written fallback caption.
            "this scene actually broke me 💀\n"
            ".\n"
            "Full 4K version is free on the secret archive — no ads, no signup.\n"
            "⬇️ Link in bio → moviefarming.com\n"
            ".\n"
            "#movies #viral #fyp #freestream #4k #cinema"
        )
        logger.warning("Using fallback caption.", account=username) # Log fallback usage.
        return fallback # Return fallback string.
    finally: # Always execute.
        for file_info in uploaded_files: # Loop through uploaded Google files.
            try: # Try block.
                client.files.delete(name=file_info.name) # API call to delete file from Google servers to save quota.
            except Exception: # Catch errors.
                pass # Ignore.

def get_video_info(input_path): # Defines a function to extract metadata using FFprobe.
    cmd = [ # Assemble bash command.
        FFPROBE_BIN, # FFprobe binary.
        "-v", "error", # Suppress verbose output.
        "-select_streams", "v:0", # Target first video stream.
        "-show_entries", "stream=width,height,r_frame_rate,duration,bit_rate", # Select specific metadata fields.
        "-of", "json", # Output as JSON.
        input_path # Target file.
    ]
    try: # Try block.
        result = subprocess.run(cmd, capture_output=True, text=True, check=True) # Run command synchronously.
        info = json.loads(result.stdout) # Parse JSON.
        stream = info['streams'][0] # Extract stream dict.
        return stream # Return dict.
    except Exception as e: # Catch errors.
        logger.error(f"Error getting video info: {e}") # Log error.
        return None # Return None.

def validate_video_integrity(input_path): # Defines a robust QA function to check for corrupted video files.
    logger.info(f"Running robust video integrity test on {os.path.basename(input_path)}...") # Log test start.
    
    if not os.path.exists(input_path): # Check if file is physically missing.
        logger.error("Integrity Test Failed: File does not exist.") # Log error.
        return False # Fail.
        
    info = get_video_info(input_path) # Get metadata.
    if not info: # If FFprobe failed...
        logger.error("Integrity Test Failed: FFprobe could not read video stream (corrupted file).") # Log error.
        return False # Fail.
    
    width = info.get('width', 0) # Extract width.
    height = info.get('height', 0) # Extract height.
    duration_str = info.get('duration', '0') # Extract duration.
    
    try: # Try safely parsing duration.
        duration = float(duration_str) # Convert to float.
    except Exception: # Catch parsing errors.
        duration = 0.0 # Default to 0.

    if not width or not height or int(width) <= 0 or int(height) <= 0: # Check if dimensions are invalid.
        logger.error(f"Integrity Test Failed: Invalid dimensions {width}x{height}.") # Log error.
        return False # Fail.
    
    if duration <= 0: # Check if duration is 0 or negative.
        logger.error("Integrity Test Failed: Duration is 0 or unreadable.") # Log error.
        return False # Fail.
    
    file_size = os.path.getsize(input_path) # Get file size from OS.
    if file_size < 100 * 1024: # Check if file is absurdly small (<100KB), indicating a broken download.
        logger.error(f"Integrity Test Failed: File size too small ({file_size / 1024:.2f} KB). Likely a broken download.") # Log error.
        return False # Fail.
        
    logger.success(f"Integrity Test Passed: {width}x{height}, {duration:.2f}s, {file_size / 1024 / 1024:.2f} MB") # Log success stats.
    return True # Pass.

def process_video_ffmpeg(input_path): # Defines the FFmpeg processing function to alter hashes and bypass TikTok duplicate detection.
    logger.info(f"Processing video: {input_path}") # Log start.
    
    if not validate_video_integrity(input_path): # QA check raw file.
        logger.error("FATAL: Raw downloaded video failed integrity test. Deleting corrupted file.") # Log failure.
        try: # Try block.
            os.remove(input_path) # Delete broken file.
        except: # Catch errors.
            pass # Ignore.
        return None # Return None to skip.
    
    if not os.path.exists(PROMOTION_IMAGES_DIR): # Check promo directory.
        try: # Try block.
            os.makedirs(PROMOTION_IMAGES_DIR) # Create it.
        except Exception as e: # Catch errors.
            logger.error(f"Failed to create promotion dir: {e}") # Log error.

    promo_image = None # Init image variable.
    if os.path.exists(PROMOTION_IMAGES_DIR): # If dir exists...
        images = [f for f in os.listdir(PROMOTION_IMAGES_DIR) if f.lower().endswith(('.jpg', '.jpeg', '.png'))] # List image files.
        if images: # If found...
            promo_image = os.path.join(PROMOTION_IMAGES_DIR, random.choice(images)) # Pick random image.
            logger.info(f"Selected promo image: {os.path.basename(promo_image)}") # Log selection.
    
    if not promo_image: # If none found...
        logger.warning("No promo image found. Applying only audio/visual filters.") # Warn that watermarking is skipped.
    
    output_path = os.path.splitext(input_path)[0] + "_processed.mp4" # Construct output filename.
    
    info = get_video_info(input_path) # Get metadata.
    width = info.get('width') # Extract width.
    height = info.get('height') # Extract height.
    
    cmd = [FFMPEG_BIN, "-y", "-i", input_path] # Start FFmpeg command array.
    filter_complex = [] # Init filter array.
    
    # Add visual saturation/contrast tweaks to alter MD5 hash.
    filter_complex.append(f"[0:v]fps=30,eq=saturation=1.3:contrast=1.1:brightness=0.02[v_main]")
    # Add audio pitch/speed tweaks to alter audio fingerprint.
    filter_complex.append(f"[0:a]asetrate=44100*1.03,atempo=1/1.03,volume=1.05[a_main]")
    
    if promo_image: # If watermarking...
        cmd.extend(["-loop", "1", "-t", "3", "-i", promo_image]) # Add image input looping for 3s.
        # Scale and crop image to match video dimensions exactly.
        filter_complex.append(f"[1:v]fps=30,scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},setsar=1[v_promo]")
        # Create silent audio track for image.
        filter_complex.append(f"anullsrc=r=44100:cl=stereo:d=3[a_promo]")
        # Stitch video and promo together.
        filter_complex.append(f"[v_main][a_main][v_promo][a_promo]concat=n=2:v=1:a=1:unsafe=1[outv][outa]")
        
        cmd.extend([ # Apply complex filter.
            "-filter_complex", ";".join(filter_complex),
            "-map", "[outv]", "-map", "[outa]"
        ])
    else: # If just tweaking...
        cmd.extend([ # Apply simple filter.
            "-filter_complex", ";".join(filter_complex),
            "-map", "[v_main]", "-map", "[a_main]"
        ])
        
    cmd.extend([ # Set encoding params.
        "-c:v", "libx264", # H264 codec.
        "-preset", "ultrafast", # Fastest encoding.
        "-crf", "26", # Lower quality/size.
        "-threads", "2", # Max 2 CPU threads.
        "-c:a", "aac", "-b:a", "128k", # AAC audio at 128kbps.
        "-vsync", "2", # Safely handle variable framerates.
        output_path # Destination.
    ])
    
    logger.debug(f"Running ffmpeg with command: {' '.join(cmd)}") # Log raw command.
    try: # Try block.
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) # Run synchronously, suppress console output.
        
        if not validate_video_integrity(output_path): # QA check output file.
            logger.error("FATAL: Processed video failed integrity test. FFmpeg encoding error.") # Log error.
            try: # Try block.
                os.remove(output_path) # Delete broken file.
            except: # Catch error.
                pass # Ignore.
            return None # Return None.
            
        try: # Try block.
            os.remove(input_path) # Delete original RAW file to save space.
        except: # Catch error.
            pass # Ignore.
            
        logger.success(f"Processing complete: {output_path}") # Log success.
        return output_path # Return final path.
        
    except subprocess.CalledProcessError as e: # Catch FFmpeg crash.
        logger.error(f"FFmpeg failed with error code {e.returncode}!") # Log error code.
        return None # Return None.

def human_type(element, text, min_delay=0.05, max_delay=0.15, account=None): # Defines a helper function to simulate human typing.
    for char in text: # Loop over characters.
        check_interaction_pause(account) # Check if human is driving.
        element.send_keys(char) # Send single keystroke via Selenium.
        time.sleep(random.uniform(min_delay, max_delay)) # Sleep randomly between strokes.

def human_warmup_scroll(driver, max_time_seconds=120, account=None): # Defines a function to scroll the TikTok ForYou page to build algorithmic trust.
    logger.info(f"🧠 WARMUP: Watching TikTok ForYou Page for {max_time_seconds//60} minutes to build Trust Score...", account=account) # Log start.
    try: # Try block.
        driver.get("https://www.tiktok.com/foryou?lang=en") # Navigate to FYP.
        dyn_sleep(6, account=account) # Sleep to let React app load.
        
        start_time = time.time() # Record start time.
        scrolls = 0 # Init counter.

        while time.time() - start_time < max_time_seconds: # Loop until duration expires.
            dyn_sleep(14, account=account) # Watch video for ~14s.
            
            ActionChains(driver).send_keys(Keys.ARROW_DOWN).perform() # Press Down Arrow key to scroll to next video.
            scrolls += 1 # Increment counter.
            
            if scrolls % 3 == 0: # Every 3rd scroll...
                logger.debug(f"Watched {scrolls} TikToks. Blending in...", account=account) # Print debug log.
                
        logger.success(f"Warmup complete. Watched ~{scrolls} TikToks.", account=account) # Log completion.
    except Exception as e: # Catch random crashes.
        logger.warning(f"Warmup scroll interrupted (safe to ignore): {e}", account=account) # Log warning, don't crash.

def get_driver(profile_path): # Defines the massive function to initialize the heavily-patched anti-detect Chrome browser.
    logger.section("INITIALIZING STEALTH BROWSER") # Print section header.
    
    os.environ["DBUS_SESSION_BUS_ADDRESS"] = "/dev/null" # Mute dbus warnings.
    
    # --- FIX FOR "cannot create temp dir for unpacking extensions" ---
    os.environ["TMPDIR"] = tempfile.gettempdir() # Explicitly set OS temp directory to fix Android unpacking crashes.
    
    # --- STRICTLY ENFORCE GLOBAL DISPLAY PORT FOR TIKTOK ---
    os.environ["DISPLAY"] = ":100" # Forcefully injects the Xvfb port 100 directly into the OS environment so Chrome knows exactly where to render.
    
    DESKTOP_USER_AGENTS = [ # List of modern Desktop User Agents.
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15",
    ]
    user_agent = random.choice(DESKTOP_USER_AGENTS) # Pick random UA.
    logger.info(f"User-Agent: {user_agent[:60]}...") # Log snippet.
    
    nh_browser = shutil.which('chromium') or shutil.which('chromium-browser') # Find Chromium path.
    nh_driver = shutil.which('chromedriver') # Find Chromedriver path.

    options = Options() # Init Chrome Options object.

    options.add_argument('--no-sandbox') # Disable sandbox for root/Termux execution.
    options.add_argument('--disable-setuid-sandbox') # Disable sandbox further.
    options.add_argument('--disable-seccomp-filter-sandbox')  # Disable sandbox further.
    options.add_argument('--disable-dev-shm-usage')  # Fix low shared memory crash.
    options.add_argument('--disable-gpu') # Disable hardware acceleration.
    options.add_argument('--disable-software-rasterizer') # Disable software rasterizer to save CPU.
    options.add_argument('--disable-features=VizDisplayCompositor') # Disable advanced compositing to save RAM.
    options.add_argument('--ozone-platform=x11')  # Force X11 backend to match Xvfb.
    options.add_argument('--no-zygote') # Disable zygote fork to save RAM.
    options.add_argument('--ignore-certificate-errors') # Ignore SSL errors.
    
    # --- FIX FOR "cannot create temp dir for unpacking extensions" ---
    options.add_argument('--disable-extensions') # Completely disable extensions to save RAM and fix temp dir crashes.
    
    options.add_argument('--renderer-process-limit=1') # Limit Chrome to 1 renderer process.
    options.add_argument('--js-flags="--max-old-space-size=512"') # Limit V8 JS engine to 512MB RAM.
    options.add_argument('--disable-accelerated-video-decode') # Disable hardware video decode.
    options.add_argument('--disable-features=HardwareMediaKeyStack,MediaEngagementBypass') # Disable media keys.
    options.add_argument('--disable-background-timer-throttling') # Keep background scripts running.
    options.add_argument('--disable-backgrounding-occluded-windows') # Don't freeze off-screen windows.
    options.add_argument('--disable-ipc-flooding-protection') # Disable IPC limits to prevent Selenium crash.
    options.add_argument('--disable-breakpad') # Disable crash reporting.
    options.add_argument('--disk-cache-size=10485760') # Restrict disk cache to ~10MB.
    
    if not os.environ.get('DISPLAY'): # If no display variable exists...
        logger.info("No virtual display detected. Running in standard headless mode.") # Log headless mode.
        options.add_argument('--headless=new') # Run headless.
    else: # If Xvfb is running...
        logger.info("Virtual Display (xvfb) detected. Running in GUI mode for maximum stealth!") # Log true GUI mode.

    options.add_argument('--disable-blink-features=AutomationControlled') # Hide 'webdriver = true' flag.
    options.add_experimental_option("excludeSwitches", ["enable-automation"]) # Hide automation warning banner.
    options.add_experimental_option('useAutomationExtension', False) # Disable internal automation extension.
    
    options.add_argument('--disable-infobars') # Disable UI infobars.
    options.add_argument('--disable-popup-blocking') # Allow popups.
    options.add_argument('--disable-notifications') # Silence notification requests.
    options.add_argument('--no-first-run') # Skip welcome wizard.
    options.add_argument('--password-store=basic') # Use basic unencrypted password store.
    options.add_argument(f'--user-agent={user_agent}') # Inject spoofed User-Agent.
    options.add_argument('--window-size=1920,1080') # Force 1080p resolution.
    options.add_argument('--start-maximized') # Start maximized.
    options.add_argument('--mute-audio') # Mute browser audio at OS level.
    
    os.makedirs(profile_path, exist_ok=True) # Ensure profile path exists.
    options.add_argument(f'--user-data-dir={profile_path}') # Set profile path to persist cookies.
    options.set_capability('goog:loggingPrefs', {'performance': 'ALL'}) # Enable performance logging for network interception.

    with DRIVER_LOCK: # Acquire thread lock to prevent simultaneous Chromedriver booting.
        logger.info("Acquired DRIVER_LOCK, launching Native ARM Chrome with Patched Binary...") # Log intent.
        driver = None # Init variable.
        log_path = os.path.join(profile_path, "chromedriver.log") # Set driver log path.
        
        for attempt in range(1, 4):  # Allow up to 3 boot attempts.
            try: # Try block.
                if not nh_driver or not nh_browser: # Sanity check.
                    raise Exception("System chromium/chromedriver not found.") # Throw error.

                service = Service(executable_path=nh_driver, service_args=["--verbose", f"--log-path={log_path}"]) # Configure Chromedriver service.
                options.binary_location = nh_browser # Set Chromium location.

                driver = webdriver.Chrome(service=service, options=options) # Instantiate browser.
                logger.success(f"Native ChromeDriver successfully initialized (attempt {attempt})!") # Log success.
                break # Break retry loop.
            except Exception as e: # Catch boot failures.
                logger.error(f"Attempt {attempt} failed: {e}") # Log error.
                        
                if attempt < 3: # If under limit...
                    logger.warning(f"Retrying Chrome init in 10s...") # Warn.
                    time.sleep(10) # Sleep.
                else: # If limit reached...
                    logger.error("All Chrome launch attempts failed.") # Log critical failure.
                    raise e # Throw error to crash thread.
                    
        time.sleep(5) # Sleep 5s to let browser settle.
    
    # Custom stealth JS payload to overwrite variables Datadome/TikTok look for.
    stealth_js = """
    Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
    Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });
    Object.defineProperty(navigator, 'languages', { get: () => ['en-US', 'en'] });
    window.chrome = { runtime: {} };
    const originalQuery = window.navigator.permissions.query;
    window.navigator.permissions.query = (parameters) => (
        parameters.name === 'notifications' ?
            Promise.resolve({ state: Notification.permission }) :
            originalQuery(parameters)
    );
    console.log('[STEALTH] Anti-detection scripts injected successfully');
    """
    
    try: # Try CDP injection.
        driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {'source': stealth_js}) # Inject stealth script via DevTools protocol so it runs before HTML loads.
        logger.success("Stealth JS injected!") # Log success.
    except Exception as e: # Catch CDP errors.
        logger.warning(f"CDP stealth injection failed: {e}") # Log warning.
        try: # Try direct JS execution fallback.
            driver.execute_script(stealth_js)
        except:
            pass # Ignore.
    
    driver.set_window_size(1920, 1080) # Force 1080p resolution again to be safe.
    logger.info(f"Profile: {profile_path}") # Log profile path.
    logger.success("Browser ready with MAXIMUM anti-detection!") # Final log.
    
    return driver # Return armed webdriver.

def check_for_captcha_and_wait(driver, account_name): # Defines a specific function to pause the bot if TikTok throws its slider/puzzle Captcha.
    logger.info("Checking for TikTok Captcha/Verification...") # Log intent.
    
    dyn_sleep(5, account=account_name) # Sleep dynamically to let Captcha element render if present.
    
    captcha_selectors = [ # Define an array of XPaths mapping to known TikTok Captcha UI elements.
        "//*[@id='captcha_close_button']",
        "//img[@alt='Verify that you’re not a robot']",
        "//div[contains(@class, 'captcha')]",
        "//div[@id='loginContainer']//iframe" # Often Captchas are buried inside iframes.
    ]
    
    captcha_present = False # Initialize boolean.
    for sel in captcha_selectors: # Loop over selectors.
        if find_elements(driver, [sel]): # Use non-blocking find_elements helper to instantly check the DOM.
            captcha_present = True # If any match is found, flag it.
            break # Break loop early.

    if captcha_present: # If captcha detected...
        pause_for_challenge(account_name) # Trigger the specific Captcha UI pause in the dashboard (turns cell yellow).
        dyn_sleep(3, account=account_name) # After human solves it and resumes, sleep 3s to let the post-captcha redirect occur.

def selenium_login(driver, username, password): # Defines the function to handle TikTok's highly fortified login flow.
    account_name = getattr(driver, 'account_name', None) # Get account context for logging.
    
    logger.info("Navigating to TikTok to verify login status...", account=account_name) # Log intent.
    driver.get("https://www.tiktok.com/") # Navigate to TikTok homepage.
    dyn_sleep(5, account=account_name) # Sleep for heavy React bundle.
    
    login_s = SELECTORS.get('login', {}) # Fetch login XPaths from selectors.json.
    
    try: # Try block to see if we are already logged in via cached Chrome cookies.
        wait_for_element(driver, login_s.get('profile_icon', ["//a[@data-e2e='profile-icon']", "//div[@data-e2e='nav-profile']"]), timeout=5) # Look for profile icon in header.
        logger.info("Already logged in to TikTok.") # Log success.
        return # Exit function early.
    except TimeoutException: # If profile icon not found...
        pass # Proceed to actual login flow.

    logger.info("Initiating TikTok login sequence...") # Log intent.
    try: # Giant try block wrapping the fragile login sequence.
        logger.debug("Attempting to click header login button...", account=account_name) # Debug log.
        try: # Try block to click the 'Log in' button on the homepage header.
            main_login_btn = wait_for_element(driver, login_s.get('main_login_btn', ["//button[@id='header-login-button']"]), timeout=5, clickable=True) # Look for button.
            main_login_btn.click() # Click it.
            dyn_sleep(3, account=account_name) # Sleep for modal overlay to load.
        except Exception: # If header button missing/intercepted...
            logger.debug("Header login button not found, navigating directly to /login", account=account_name) # Debug log.
            driver.get("https://www.tiktok.com/login") # Fallback: Force navigate browser directly to the dedicated login URL.
            dyn_sleep(5, account=account_name) # Sleep.

        logger.debug("Selecting 'Use phone or email'...", account=account_name) # Debug log.
        use_phone_email = wait_for_element(driver, login_s.get('use_phone_email', ["//div[text()='Use phone or email']", "//div[contains(text(), 'phone / email')]"]), timeout=10, clickable=True) # Find the first menu option.
        use_phone_email.click() # Click it.
        dyn_sleep(2, account=account_name) # Sleep.

        logger.debug("Switching to 'Email/Username' tab...", account=account_name) # Debug log.
        use_email_tab = wait_for_element(driver, login_s.get('use_email_tab', ["//a[@href='/login/phone-or-email/email']", "//div[@data-e2e='email-tab']"]), timeout=5, clickable=True) # Find the specific email tab (default is phone).
        use_email_tab.click() # Click it.
        dyn_sleep(2, account=account_name) # Sleep.

        logger.debug("Entering credentials...", account=account_name) # Debug log.
        username_input = wait_for_element(driver, login_s.get('username', ["//input[@name='username']", "//input[@placeholder='Email or username']"]), timeout=10) # Find username box.
        password_input = wait_for_element(driver, login_s.get('password', ["//input[@type='password']", "//input[@autocomplete='new-password']"]), timeout=5) # Find password box.
        
        human_type(username_input, username, account=account_name) # Slowly type username.
        dyn_sleep(1, account=account_name) # Sleep.
        human_type(password_input, password, account=account_name) # Slowly type password.
        
        logger.debug("Clicking Login submit...", account=account_name) # Debug log.
        login_btn = wait_for_element(driver, login_s.get('submit_btn', ["//button[@data-e2e='login-button']", "//button[@type='submit']"]), timeout=5, clickable=True) # Find submit button.
        check_interaction_pause(account_name) # Check if human is driving.
        login_btn.click() # Click it.
        logger.info("Submitted login credentials.", account=account_name) # Log submission.

        check_for_captcha_and_wait(driver, account_name) # Immediately call the captcha check function, freezing here if TikTok throws a puzzle.
        
        try: # Try block to verify that the login actually worked and we were redirected back to a logged-in state.
            # Waits up to 20 seconds using an anonymous lambda function that constantly checks the current URL and the DOM for proof of login.
            WebDriverWait(driver, 20).until(lambda d: "foryou" in d.current_url or "explore" in d.current_url or "@" in d.current_url or len(find_elements(d, login_s.get('profile_icon', ["//a[@data-e2e='profile-icon']"]))) > 0)
            logger.success("TikTok login sequence complete and verified.", account=account_name) # Log absolute success.
        except TimeoutException: # If verification times out...
            logger.error("Login verification timed out. Captcha might have re-appeared or redirect failed.", account=account_name) # Log failure.
            raise Exception("Login verification failed.") # Throw exception to crash thread and retry.

    except Exception as e: # Catch any major errors in the login flow.
        logger.error(f"Login failed: {e}") # Log error.
        raise e # Throw error.

def save_cookies_netscape(driver, filepath): # Defines a helper function to export Selenium cookies for yt-dlp.
    with open(filepath, 'w') as f: # Open file in write mode.
        f.write("# Netscape HTTP Cookie File\n") # Write Netscape header.
        for cookie in driver.get_cookies(): # Loop through active Selenium cookies.
            domain = cookie.get('domain', '') # Extract domain.
            flag = 'TRUE' if domain.startswith('.') else 'FALSE' # Determine flag.
            path = cookie.get('path', '/') # Extract path.
            secure = 'TRUE' if cookie.get('secure') else 'FALSE' # Determine secure flag.
            expiration = str(int(cookie.get('expiry', time.time() + 3600))) # Extract expiry.
            name = cookie.get('name', '') # Extract name.
            value = cookie.get('value', '') # Extract value.
            f.write(f"{domain}\t{flag}\t{path}\t{secure}\t{expiration}\t{name}\t{value}\n") # Write formatted string.

def download_with_ytdlp(driver, url, output_folder, cookie_file): # Defines a function to leverage yt-dlp to download TikToks without watermarks.
    logger.info(f"Attempting download with yt-dlp: {url}") # Log intent.
    try: # Try block.
        save_cookies_netscape(driver, cookie_file) # Dump fresh TikTok cookies to disk.
        
        ydl_opts = { # Configure yt-dlp.
            'outtmpl': os.path.join(output_folder, '%(id)s.%(ext)s'), # Set output template.
            'format': 'bestvideo+bestaudio/best',  # Request highest quality.
            'merge_output_format': 'mp4', # Force MP4.
            'cookiefile': cookie_file, # Pass cookies.
            'quiet': True, # Suppress logs.
            'no_warnings': True, # Suppress warnings.
            'ffmpeg_location': FFMPEG_BIN # Point to verified FFmpeg binary.
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl: # Initialize yt-dlp.
            info = ydl.extract_info(url, download=True) # Fetch metadata and trigger download.
            filename = ydl.prepare_filename(info) # Get local filename.
            base, _ = os.path.splitext(filename) # Split extension.
            final_filename = base + ".mp4" # Re-append mp4.
            
            if os.path.exists(final_filename): # If final file exists...
                 logger.success(f"yt-dlp success: {final_filename}") # Log success.
                 return final_filename # Return path.
            elif os.path.exists(filename): # Fallback check.
                 return filename # Return path.
            
    except Exception as e: # Catch yt-dlp errors (common if TikTok blocks the IP).
        logger.warning(f"yt-dlp failed: {e}") # Log warning.
    finally: # Always execute.
        if os.path.exists(cookie_file): # If cookie file exists...
            try: # Try.
                os.remove(cookie_file) # Delete for security.
            except: # Catch.
                pass # Ignore.
    return None # Return None on failure.

def selenium_download_video(driver, reel_link, output_folder, cookie_file, grid_thumbnail_url=None): # Defines the main TikTok download coordinator.
    account_name = getattr(driver, 'account_name', None) # Get account context.
    logger.info(f"Attempting to download {reel_link}") # Log intent.
    
    # TikTok downloading is simpler than Instagram because yt-dlp works very reliably on TikTok.
    ytdlp_path = download_with_ytdlp(driver, reel_link, output_folder, cookie_file) # Attempt yt-dlp download.
    if ytdlp_path: # If successful...
        return process_video_ffmpeg(ytdlp_path) # Pass immediately to FFmpeg to alter hashes and bypass duplicate detection.

    logger.error("Failed to download the TikTok video.", account=account_name) # If yt-dlp failed, log error.
    return None # Return None.

def selenium_upload_reel(driver, video_path, caption, thumbnail_path=None): # Defines the complex UI automation function for TikTok Studio uploading.
    account_name = getattr(driver, 'account_name', None) # Get account context.
    logger.info("Starting TikTok upload process...", account=account_name) # Log intent.
    
    up_s = SELECTORS.get('upload_flow', {}) # Load upload XPaths from selectors.json.
    
    logger.debug("Navigating to TikTok Studio Upload page...", account=account_name) # Debug log.
    driver.get("https://www.tiktok.com/tiktokstudio/upload?from=webapp&tab=video") # Force browser directly to the dedicated TikTok Studio upload URL.
    dyn_sleep(8, account=account_name) # Sleep heavily to let the massive React application load.
    
    check_interaction_pause(account_name) # Check if human is driving.
    
    try: # Giant try block wrapping the upload flow.
        # Check for and switch to iframe if present. TikTok Studio is notoriously built entirely inside a cross-domain iframe.
        iframes = driver.find_elements(By.TAG_NAME, "iframe") # Search DOM for all iframe tags.
        if iframes: # If any exist...
            driver.switch_to.frame(iframes[0]) # Tell Selenium to enter the context of the first iframe (TikTok Studio).
            logger.debug("Switched to TikTok Creator Center iframe.", account=account_name) # Debug log.
            
        # 1. Upload File
        logger.debug("Injecting video file into DOM...", account=account_name) # Debug log.
        file_input = wait_for_element(driver, up_s.get('file_input', ["//input[@type='file' and @accept='video/*']", "//input[@type='file']"]), timeout=15) # Find the hidden file input tag.
        file_input.send_keys(os.path.abspath(video_path)) # Inject the absolute path of the local video directly into the HTML tag, bypassing the OS file picker.
        
        logger.info("Video file injected. Waiting 15s for TikTok to process upload...", account=account_name) # Log intent.
        dyn_sleep(15, account=account_name)  # Sleep heavily to allow TikTok's frontend to chunk and upload the file to their servers.

        # 2. Dismiss random popups
        try: # Try block to catch the annoying "Turn on Copyright Check" popup.
            logger.debug("Checking for 'Turn on copyright check' popup...", account=account_name) # Debug.
            turn_on_btn = find_elements(driver, up_s.get('turn_on_btn', ["//button[.//div[text()='Turn on']]"])) # Check DOM instantly.
            if turn_on_btn: # If found...
                turn_on_btn[0].click() # Click it.
                logger.debug("Dismissed 'Turn on' popup.", account=account_name) # Log.
                dyn_sleep(2, account=account_name) # Sleep.
        except Exception: # Catch errors.
            pass # Ignore.

        try: # Try block to catch the annoying "New Features" tooltip popup.
            logger.debug("Checking for 'Got it / New Features' popup...", account=account_name) # Debug.
            got_it_btn = find_elements(driver, up_s.get('got_it_btn', ["//button[.//div[text()='Got it']]"])) # Check DOM instantly.
            if got_it_btn: # If found...
                got_it_btn[0].click() # Click it.
                logger.debug("Dismissed 'Got it' popup.", account=account_name) # Log.
                dyn_sleep(2, account=account_name) # Sleep.
        except Exception: # Catch errors.
            pass # Ignore.

        check_interaction_pause(account_name) # Check human.
        
        # 3. Caption Entry
        logger.debug("Looking for caption editor textarea...", account=account_name) # Debug.
        caption_selectors = up_s.get('caption_area', [ # Array of XPaths to find TikTok's DraftJS/Lexical caption editor.
            "//div[contains(@class, 'public-DraftEditor-content')]",
            "//div[@role='combobox' and @contenteditable='true']"
        ])
        
        caption_area = None # Init variable.
        for sel in caption_selectors: # Loop over selectors.
            try: # Try block.
                caption_area = WebDriverWait(driver, 8).until(EC.element_to_be_clickable((By.XPATH, sel))) # Wait 8s for it to become clickable.
                break # Break loop.
            except Exception: # Catch timeout.
                continue # Try next selector.
        
        if not caption_area: # If text box is totally missing...
            raise Exception("CRITICAL: Could not find TikTok caption textarea with any selector!") # Throw critical exception to trigger Error Pause.
        
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", caption_area) # Uses JS to force the browser to scroll the text box into the center of the viewport.
        time.sleep(0.5) # Sleep for scroll animation.
        caption_area.click() # Click to focus.
        dyn_sleep(1, account=account_name) # Sleep.
        
        caption_injected = False # Init success flag.
        
        def is_box_filled(el): # Helper function to verify if text actually made it into the box.
            try: # Try block.
                val = (el.text or el.get_attribute('textContent') or el.get_attribute('innerText') or "").strip() # Extracts text using 3 fallback JS properties.
                return len(val) > 10 # Returns True if more than 10 characters exist.
            except Exception: # Catch errors.
                return False # Return False.

        try: # Primary Injection Strategy: Raw DOM Event Spoofing.
            logger.debug("Attempting stealth JS DraftEditor event injection...", account=account_name) # Debug.
            driver.execute_script("""
                var el = arguments[0];
                var txt = arguments[1];
                el.focus();
                el.innerText = txt;
                el.dispatchEvent(new InputEvent('input', { bubbles: true, cancelable: true, data: txt }));
                el.dispatchEvent(new Event('change', { bubbles: true }));
                el.dispatchEvent(new KeyboardEvent('keydown', { bubbles: true, cancelable: true, key: ' ', code: 'Space' }));
                el.dispatchEvent(new KeyboardEvent('keyup', { bubbles: true, cancelable: true, key: ' ', code: 'Space' }));
            """, caption_area, caption) # Injects text and fires 4 separate JS events to trick DraftJS into registering the change.
            dyn_sleep(2, account=account_name) # Sleep to let React render.
            if is_box_filled(caption_area): # Check success.
                caption_injected = True # Mark success.
        except Exception: # Catch JS errors.
            pass # Ignore.
        
        if not caption_injected: # Secondary Strategy: Clipboard paste.
            logger.warning("DraftEditor JS injection failed. Falling back to clipboard paste...", account=account_name) # Warn.
            try: # Try block.
                caption_area.click() # Re-focus box.
                time.sleep(0.5) # Wait.
                ActionChains(driver).key_down(Keys.CONTROL).send_keys('a').key_up(Keys.CONTROL).send_keys(Keys.BACKSPACE).perform() # Simulates CTRL+A and BACKSPACE to clear any default text.
                time.sleep(0.5) # Wait.
                
                pyperclip.copy(caption) # Copies the AI text to the Operating System's physical clipboard.
                ActionChains(driver).key_down(Keys.CONTROL).send_keys('v').key_up(Keys.CONTROL).perform() # Simulates CTRL+V to paste into the browser.
                time.sleep(2) # Wait for React to process the paste.
                caption_area.send_keys(" ")  # Simulates pressing Spacebar to force TikTok to parse any hashtags we pasted.
                
                if is_box_filled(caption_area): # Check success.
                    caption_injected = True # Mark success.
            except Exception: # Catch errors.
                pass # Ignore.

        if not caption_injected: # Tertiary Strategy: Slow simulated human typing.
            logger.warning("Clipboard paste failed. Falling back to raw human typing...", account=account_name) # Warn.
            try: # Try block.
                caption_area.click() # Focus.
                time.sleep(0.5) # Wait.
                for char in caption: # Loop over every single character.
                    caption_area.send_keys(char) # Send via Selenium.
                    time.sleep(random.uniform(0.01, 0.04)) # Wait tiny micro-delays between strokes.
            except Exception: # Catch errors.
                pass # Ignore.
        
        dyn_sleep(3, account=account_name) # Final sleep to let hashtags resolve visually.
        check_interaction_pause(account_name) # Check human.
        
        # 4. Click Post
        logger.debug("Looking for Post button...", account=account_name) # Debug.
        post_btn = wait_for_element(driver, up_s.get('post_btn', ["//button[@data-e2e='post_video_button']", "//button[.//div[text()='Post']]"]), timeout=15, clickable=True) # Look for Post button.
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", post_btn) # Use JS to scroll it into the center of the viewport to prevent "Element is not clickable" errors.
        time.sleep(1) # Wait for scroll.
        post_btn.click() # Click it.
        logger.info("Post button clicked. Waiting for confirmation redirect...", account=account_name) # Log intent.
        
        # 5. Wait for Success Indicator
        try: # Try block to wait for TikTok to process and upload the video.
            wait_for_element(driver, up_s.get('success_indicator', ["//div[@data-tt='components_PostTable_Absolute']", "//div[contains(text(), 'Manage your posts')]"]), timeout=45) # Waits up to 45s for the post-upload "Manage Posts" table to appear.
            logger.success("Upload confirmed! Video is live.", account=account_name) # Log absolute success.
        except TimeoutException: # If the 45s wait times out...
            if "tiktokstudio/content" in driver.current_url: # Fallback check: Did the browser at least successfully redirect to the content manager URL?
                logger.success("Upload confirmed via URL redirect.", account=account_name) # Assume success based on URL.
            else: # If not...
                logger.warning("Upload confirmation took too long. Check dashboard.", account=account_name) # Log a warning (sometimes TikTok gets stuck processing but the video still goes live later).
                raise Exception("Upload verification timed out.") # Throw error to retry/flag.
                
        # Switch back to default content if we were in an iframe
        try: driver.switch_to.default_content() # Tell Selenium to exit the TikTok Studio iframe and go back to the main document context so it doesn't break later logic.
        except: pass # Ignore errors.

    except Exception as e: # Catch any major failure anywhere in the entire upload flow.
        driver.save_screenshot(os.path.join(os.getcwd(), "tiktok_upload_error.png")) # Dump a screenshot of the crash to the hard drive for debugging.
        raise e # Throw error to trigger the Error Pause mechanism.

def get_reels_from_profile(driver, target_username, max_count=10): # Defines a function to scrape video URLs from a target TikTok user's profile.
    account_name = getattr(driver, 'account_name', None) # Get account context.
    logger.info(f"Scraping videos from TikTok profile @{target_username}...", account=account_name) # Log intent.
    driver.get(f"https://www.tiktok.com/@{target_username}?lang=en") # Force navigation directly to the target user's profile page.
    dyn_sleep(5, account=account_name) # Sleep to let the massive React grid load.
    
    reels_data = {} # Initialize empty dictionary to hold {URL: Thumbnail}.
    scroll_attempts = 0 # Initialize counter.
    max_scrolls = 10 # Set higher scroll limit for TikTok since profiles are dense.
    
    last_height = driver.execute_script("return document.body.scrollHeight") # Measure starting pixel height of the page.
    
    scraping_s = SELECTORS.get('scraping', {}) # Fetch scraping XPaths from selectors.json.
    link_selectors = scraping_s.get('reel_link', ["//div[@data-e2e='user-post-item']//a", "//a[contains(@href, '/video/')]"]) # Array of XPaths to find video links.
    thumb_selectors = scraping_s.get('thumbnail_img', [".//img", ".//video"]) # Array of XPaths to find thumbnails inside those links.
    
    while len(reels_data) < max_count and scroll_attempts < max_scrolls: # Loop until limit reached.
        links = find_elements(driver, link_selectors) # Fetch all links currently visible in the DOM.
        for link in links: # Loop over elements.
            try: # Try block.
                href = link.get_attribute("href") # Extract URL string.
                if href and "/video/" in href and href not in reels_data: # If it's a valid video URL and we haven't logged it yet...
                    try: # Try block.
                        img_elements = find_elements(link, thumb_selectors) # Look inside the link for an image/video tag.
                        if img_elements: # If found...
                            thumbnail_url = img_elements[0].get_attribute("src") # Extract source URL.
                            reels_data[href] = thumbnail_url # Map it.
                        else: # If not found...
                            reels_data[href] = None # Map to None.
                    except Exception: # Catch errors.
                        reels_data[href] = None # Map to None.
            except Exception: # Catch stale element errors.
                continue # Skip.
        
        if len(reels_data) >= max_count: # If we have enough data...
            break # Break loop entirely.
            
        check_interaction_pause(account_name) # Check human interaction.
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);") # Force scroll to absolute bottom of page to trigger infinite load.
        dyn_sleep(3, account=account_name) # Sleep to let new videos render.
        new_height = driver.execute_script("return document.body.scrollHeight") # Measure new height.
        
        if new_height == last_height: # If height didn't change (hit bottom)...
            scroll_attempts += 1 # Increment failure counter.
        else: # If height did change...
            scroll_attempts = 0 # Reset failure counter.
        last_height = new_height # Update tracking variable.
        
    logger.info(f"Found {len(reels_data)} TikToks.", account=account_name) # Log final count.
    return list(reels_data.items())[:max_count] # Convert dict to list, slice to exact max count, and return.

def load_ledger(ledger_file): # Defines a function to load the local JSON database of processed video IDs.
    try: # Try block.
        with open(ledger_file, "r") as f: # Open file in read mode.
            return set(json.load(f)) # Parse array into a Python Set for O(1) lookup speed and return.
    except: # Catch missing file or corrupted JSON.
        return set() # Return an empty set to start fresh.

def save_ledger(ledger, ledger_file): # Defines a function to save the memory database back to disk.
    with open(ledger_file, "w") as f: # Open file in write mode.
        json.dump(list(ledger), f, indent=4) # Convert Set back to List and write with pretty indentation.

def load_checkpoint(checkpoint_file): # Defines a function to load the last exact video ID processed.
    try: # Try block.
        with open(checkpoint_file, "r") as f: # Open file.
            return json.load(f).get("last_processed_reel_id") # Extract and return specific string.
    except: # Catch errors.
        return None # Return None.

def save_checkpoint(reel_id, checkpoint_file): # Defines a function to overwrite the checkpoint file with the newest ID.
    with open(checkpoint_file, "w") as f: # Open file in write mode.
        json.dump({"last_processed_reel_id": str(reel_id)}, f) # Write a tiny JSON dictionary containing the ID string.

def run_account_worker(account_config): # Defines the massive master function that coordinates the entire lifecycle for a single TikTok bot.
    username = account_config.get("username") # Extract bot username from config.
    password = account_config.get("password") # Extract bot password from config.
    
    # Parse source_accounts (TikTok specific: allows scraping from multiple targets)
    source_accounts_raw = account_config.get("source_accounts", "") # Extract the raw comma-separated string from config.
    if isinstance(source_accounts_raw, list): # Check if it's already an array (backward compatibility).
        source_accounts = [str(x).strip() for x in source_accounts_raw if str(x).strip()] # Clean and cast to strings.
    else: # If it's a raw string...
        source_accounts = [x.strip() for x in str(source_accounts_raw).split(",") if x.strip()] # Split by comma and strip whitespace to create an array of target usernames.
        
    max_reels = int(account_config.get("max_reels", 30)) # Extract max scrape limit.
    repost_interval = int(account_config.get("repost_interval", 3600)) # Extract base sleep time between uploads.
    custom_prompt = account_config.get("custom_prompt") # Extract custom AI prompt.
    use_thinking = account_config.get("use_thinking", True) # Extract boolean toggling the new Gemini deep-reasoning engine.

    if not username or not password: # Guard clause: check for missing credentials.
        logger.error(f"Missing credentials for account config: {account_config}") # Log error.
        return # Terminate thread.
        
    if not source_accounts: # Guard clause: check if target targets exist.
        logger.error(f"No source_accounts defined! Please add target accounts to scrape from.", account=username) # Log error.
        return # Terminate thread.

    paths = setup_account_env(username) # Generate all directory paths for this specific TikTok user.
    logger.info(f"Worker node initialized. AI Thinking: {'ENABLED' if use_thinking else 'DISABLED'}", account=username) # Log readiness.

    # --- PHASE 0: INITIAL LOGIN SYNC ---
    logger.section(f"PHASE 0: SECURING INITIAL LOGIN FOR @{username}") # Print section banner.
    with ChromeEngineLock(username): # Request the exclusive OS Queue Lock. Thread freezes here until lock is acquired.
        driver = None # Init variable.
        try: # Try block.
            driver = get_driver(paths['profile_path']) # Boot anti-detect browser.
            driver.account_name = username # Attach context.
            selenium_login(driver, username, password) # Execute TikTok login flow to ensure valid cookies.
            logger.success(f"Phase 0 Login Sync Complete.", account=username) # Log success.
        except Exception as e: # Catch crash.
            logger.error(f"Phase 0 Login failed: {e}", account=username) # Log error.
        finally: # Always execute block.
            if driver: # If browser is open...
                try:  # Try.
                    driver.quit() # Command Selenium to gracefully close the browser and kill Chromedriver.
                except:  # Catch.
                    pass # Ignore.
    
    dyn_sleep(5, account=username) # Sleep 5s after releasing the lock.

    while True: # Master infinite loop. The bot runs forever until manually killed.
        target_user = random.choice(source_accounts) # Randomly selects one of the target usernames from the array to scrape from this round.
        logger.section(f"PHASE 1: SCRAPING FROM @{target_user} FOR @{username}") # Print phase banner indicating the chosen target.
        
        with ChromeEngineLock(username): # Request OS lock for scraping phase.
            driver = None # Init.
            try: # Try block.
                driver = get_driver(paths['profile_path']) # Boot browser.
                driver.account_name = username # Attach context.
                selenium_login(driver, username, password) # Validate login session.
                ledger = load_ledger(paths['ledger_file']) # Load database of completed videos.
                
                # Scrape the specific target chosen for this round
                reels_data = get_reels_from_profile(driver, target_user, max_count=max_reels) # Execute scraping function.
                
                # Filter out already processed items immediately to save RAM.
                reels_data = [(u, t) for u, t in reels_data if u.rstrip('/').split('/')[-1] not in ledger] # Uses a list comprehension to rebuild the array, excluding any URLs whose extracted IDs already exist in the ledger.
                
                # Shuffle the findings
                random.shuffle(reels_data) # Randomizes the order of the scraped videos so the bot doesn't post them in the exact same chronological order as the target profile.
                
                logger.success(f"Found {len(reels_data)} new items to process.", account=username) # Log count.
            except Exception as e: # Catch scraping crash.
                logger.error(f"Scraping failed: {e}", account=username) # Log error.
                pause_for_error_resolution(username) # Trigger red UI error pause.
                if driver:  # After human resumes...
                    driver.quit() # Kill browser.
                smart_sleep(300, username) # Sleep 5 minutes.
                continue # Skip to next loop iteration.
            finally: # Always execute.
                if driver: # If browser open...
                    try:  # Try.
                        driver.quit() # Close browser to free RAM immediately before processing begins.
                    except:  # Catch.
                        pass # Ignore.
            
        logger.info("Browser closed to FREE RAM.", account=username) # Log RAM optimization.
        dyn_sleep(5, account=username) # Sleep.
        
        for reel_url, grid_thumbnail_url in reels_data: # Loop through every *new* video scraped from the profile.
            reel_id = reel_url.rstrip('/').split('/')[-1] # Extract the unique string ID from the end of the URL.
            
            # Re-check ledger inside loop in case another thread processed it while we were sleeping.
            ledger = load_ledger(paths['ledger_file']) # Reload ledger.
            if reel_id in ledger: continue # Skip if already processed.
                
            logger.section(f"PHASE 2: PROCESSING ITEM {reel_id}") # Print phase banner.
            
            with ChromeEngineLock(username): # Request OS lock for the heavy lifting phase.
                upload_driver = None # Init.
                try: # Massive try block wrapping core loop.
                    upload_driver = get_driver(paths['profile_path']) # Boot browser.
                    upload_driver.account_name = username # Attach context.
                    selenium_login(upload_driver, username, password) # Validate login.
                    
                    warmup_time = random.randint(120, 240) # Randomize a warmup scroll time.
                    human_warmup_scroll(upload_driver, max_time_seconds=warmup_time, account=username) # Execute algorithmic trust-building scroll on FYP.
                    
                    video_path = None # Init output variable.
                    for attempt in range(1, 3):  # Allow 2 attempts to download.
                        logger.info(f"Download Phase (Attempt {attempt}/2)...", account=username) # Log attempt.
                        video_path = selenium_download_video(upload_driver, reel_url, paths['reels_dir'], paths['cookies_file'], grid_thumbnail_url) # Execute master download function.
                        if video_path: break # If successful, break retry loop.
                        else: dyn_sleep(10, account=username) # Else sleep 10s and retry.
                            
                    if not video_path: # If both attempts failed...
                        logger.error(f"Item {reel_id} critically failed. Marking as processed to move on.", account=username) # Log error.
                        ledger.add(reel_id) # Add broken ID to database.
                        save_ledger(ledger, paths['ledger_file']) # Save database.
                        save_checkpoint(reel_id, paths['checkpoint_file']) # Save checkpoint.
                        continue  # Skip to next video.
                        
                    # Execute Gemini AI call, passing the specific use_thinking boolean flag.
                    caption = generate_caption(video_path, custom_prompt=custom_prompt, username=username, use_thinking=use_thinking)
                    
                    # Execute complex TikTok Studio UI simulation to upload the video and paste caption.
                    selenium_upload_reel(upload_driver, video_path, caption)
                    
                    human_warmup_scroll(upload_driver, max_time_seconds=random.randint(60, 120), account=username) # Execute cooldown scroll to prevent "post-and-run" detection.
                    
                    ledger.add(reel_id) # Add successful video to database.
                    save_ledger(ledger, paths['ledger_file']) # Save database.
                    save_checkpoint(reel_id, paths['checkpoint_file']) # Save checkpoint.
                    
                    try: # Try block for local cleanup.
                        os.remove(video_path) # Delete encoded video.
                        thumb_path = video_path.replace(".mp4", "_thumb.jpg")  # Construct thumbnail path.
                        if os.path.exists(thumb_path): os.remove(thumb_path) # Delete thumbnail.
                    except: pass # Ignore errors.

                except Exception as e: # Catch ANY crash.
                    logger.error(f"Error processing {reel_id}: {e}", account=username) # Log exact crash.
                    pause_for_error_resolution(username) # Trigger red UI error pause.
                finally: # Always execute.
                    if upload_driver:  # If browser open...
                        try: upload_driver.quit() # Close it.
                        except: pass # Ignore.
            
            # After releasing the lock, calculate sleep time based on user's config.
            smart_sleep(max(60, random.uniform(repost_interval - 500, repost_interval + 500)), username) # Executes smart sleep, dropping into RAM-saver mode.

if __name__ == "__main__": # Standard Python boilerplate for direct execution.
    import argparse # Imports argparse for command line flags.
    
    parser = argparse.ArgumentParser(description="Automator PRO Worker") # Init parser.
    parser.add_argument('--account', type=str, help='Run a specific account from config') # Add --account argument.
    args = parser.parse_args() # Parse arguments.

    logger.banner() # Print massive ASCII art banner.
    
    ACCOUNTS_FILE = os.path.join(SCRIPT_DIR, "config.json") # Path to TikTok config.json.
    accounts = [] # Init list.
    
    if os.path.exists(ACCOUNTS_FILE): # If config exists...
        try: # Try block.
            with open(ACCOUNTS_FILE, "r") as f: # Open it.
                accounts = json.load(f) # Load JSON array into Python list.
        except Exception: # Catch parsing errors.
            pass # Ignore.
    
    if not accounts: # If list is empty...
        logger.error("No accounts found in config.json. Exiting.") # Log error.
        exit(1) # Terminate script.
            
    if args.account: # If script was launched by dashboard targeting a specific account...
        accounts = [acc for acc in accounts if acc.get("username") == args.account] # Filter list down to just that account.
        if not accounts: # If not found...
            logger.error(f"Account {args.account} not found in config.") # Log error.
            exit(1) # Terminate.
        run_account_worker(accounts[0]) # Launch master worker loop sequentially in main thread.
    else: # If launched directly without arguments...
        workers = [] # Init list of thread objects.

        logger.section("STARTING MULTI-ACCOUNT WORKERS") # Print section header.

        for i, account in enumerate(accounts): # Loop over every account in config.
            try: # Try block.
                t = threading.Thread( # Create new thread object.
                    target=run_account_worker, # Point to master loop.
                    args=(account,), # Pass account config.
                    daemon=True # Set as daemon so it dies with main script.
                )
                t.start() # Start thread.
                workers.append(t) # Track object.

                logger.success( # Log success.
                    f"Worker thread started for @{account.get('username')}",
                    account=account.get("username")
                )

                # Stagger the initial boot to prevent massive CPU spike on startup
                if i < len(accounts) - 1: # If not the final account...
                    logger.info("Waiting 30s before initiating next worker...") # Log wait.
                    time.sleep(30) # Sleep 30s so Chrome boot sequences don't overlap and crash OS.

            except Exception as e: # Catch threading errors.
                logger.error( # Log error.
                    f"Failed to start worker for @{account.get('username')}: {e}"
                )

        logger.success(f"{len(workers)} worker(s) active.") # Log total active count.

        try: # Try block wrapping infinite keep-alive loop.
            while True: # Infinite loop.
                alive_workers = [w for w in workers if w.is_alive()] # Count how many threads are still responding.

                if len(alive_workers) != len(workers): # If count drops (invisible crash)...
                    logger.warning( # Log warning.
                        f"Some workers stopped unexpectedly. Alive: {len(alive_workers)}/{len(workers)}"
                    )

                uptime = datetime.datetime.now() - logger._stats["start_time"] # Calculate total uptime.

                logger.info( # Print periodic heartbeat.
                    f"System running | Uptime: {str(uptime).split('.')[0]} | "
                    f"Workers Alive: {len(alive_workers)}"
                )

                time.sleep(300) # Sleep 5 minutes between health checks.

        except KeyboardInterrupt: # Catches user pressing CTRL+C.
            logger.warning("Shutdown signal received. Exiting gracefully...") # Log intent.
            os._exit(0) # Forcibly terminate Python process tree immediately.