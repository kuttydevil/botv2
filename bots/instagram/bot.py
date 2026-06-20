
import os # Imports the 'os' module to interact with the operating system (file paths, environment variables).
import sys # Imports the 'sys' module to access system-specific parameters and command-line arguments.
import time # Imports the 'time' module to handle delays, sleeping, and timestamps.
import json # Imports the 'json' module to read and write configuration files and local databases.
import shutil # Imports the 'shutil' module for high-level file operations like copying or deleting folders.
import random # Imports the 'random' module to generate random numbers for delays, avoiding bot detection.
import requests # Imports the 'requests' module to make HTTP requests (e.g., downloading images/videos or querying APIs).
import datetime # Imports the 'datetime' module to track start times, calculate uptimes, and format log timestamps.
import threading # Imports the 'threading' module to run multiple Instagram accounts concurrently in the background.
import tempfile # Imports the 'tempfile' module to locate the OS temporary directory for storing Chrome profiles.
import re # Imports the 're' module (Regular Expressions) to parse text, extract IDs, and clean up AI responses.
import subprocess # Imports the 'subprocess' module to spawn external programs like FFmpeg or kill commands.
import fcntl # Imports the 'fcntl' module to implement OS-level file locking, preventing multiple bots from opening Chrome simultaneously.
from typing import Optional, List, Set # Imports type hinting tools to make the code more readable and easier to debug.

from google import genai # Imports the official Google GenAI SDK to interact with the Gemini API.
from google.genai import types # Imports type definitions for configuring the Gemini API request (e.g., setting temperature).
from tqdm import tqdm # Imports the 'tqdm' module to display progress bars in the terminal during AI processing waits.
import yt_dlp # Imports the 'yt-dlp' module, a powerful video downloader used here to bypass Instagram's basic download protections.
import pyperclip # Imports the 'pyperclip' module to interact with the system clipboard (used as a fallback for pasting text).

from selenium import webdriver # Imports the main Selenium webdriver module to control the Chrome browser.
from selenium.webdriver.chrome.service import Service # Imports the Service class to manage the Chromedriver executable process.
from selenium.webdriver.chrome.options import Options # Imports the Options class to configure Chrome startup flags (like headless mode or proxy).
from selenium.webdriver.common.by import By # Imports the 'By' class to specify how to locate elements (e.g., By.XPATH).
from selenium.webdriver.common.keys import Keys # Imports the 'Keys' class to simulate keyboard inputs like ENTER or SPACE.
from selenium.webdriver.common.action_chains import ActionChains # Imports ActionChains to string together complex mouse and keyboard interactions.
from selenium.webdriver.support.ui import WebDriverWait # Imports WebDriverWait to pause script execution until a specific condition is met in the browser.
from selenium.webdriver.support import expected_conditions as EC # Imports common expected conditions (like waiting for an element to become clickable).
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException # Imports specific Selenium errors so the script can catch and handle them gracefully.

# --- FFMPEG TERMUX PATH FIX ---
TERMUX_FFMPEG = "/data/data/com.termux/files/usr/bin/ffmpeg" # Defines the absolute path to the FFmpeg executable on Termux (Android).
TERMUX_FFPROBE = "/data/data/com.termux/files/usr/bin/ffprobe" # Defines the absolute path to the FFprobe executable on Termux.

FFMPEG_BIN = TERMUX_FFMPEG if os.path.exists(TERMUX_FFMPEG) else (shutil.which('ffmpeg') or 'ffmpeg') # Uses the Termux path if it exists, otherwise asks the OS where FFmpeg is installed.
FFPROBE_BIN = TERMUX_FFPROBE if os.path.exists(TERMUX_FFPROBE) else (shutil.which('ffprobe') or 'ffprobe') # Uses the Termux path if it exists, otherwise asks the OS where FFprobe is installed.

# --- LOGGING SETUP ---
class Logger: # Defines a custom Logger class to format console output beautifully with colors and icons.
    RESET = "\033[0m" # ANSI escape code to reset terminal formatting back to default.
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
    
    ICON_INFO = "ℹ" # Unicode icon representing general information.
    ICON_SUCCESS = "✓" # Unicode icon representing a successful operation.
    ICON_WARN = "⚠" # Unicode icon representing a warning.
    ICON_ERROR = "✗" # Unicode icon representing a critical failure.
    ICON_DEBUG = "⚙" # Unicode icon representing debug/background operations.
    ICON_ROCKET = "🚀" # Unicode icon representing the start of a major new phase.
    
    _stats = { # A private class dictionary to keep track of running statistics for the session.
        "reels_processed": 0, # Integer tracking how many total videos have been uploaded.
        "uploads_success": 0, # Integer tracking successful uploads.
        "uploads_failed": 0, # Integer tracking failed uploads.
        "start_time": None # Placeholder for the exact datetime when the script started.
    }
    
    @staticmethod # Decorator indicating this method doesn't rely on class or instance state.
    def _timestamp(): # Defines a helper method to generate a full date/time string.
        return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S") # Returns the current time formatted as Year-Month-Day Hour:Minute:Second.
    
    @staticmethod # Decorator indicating this method doesn't rely on class or instance state.
    def _short_time(): # Defines a helper method to generate just the time string.
        return datetime.datetime.now().strftime("%H:%M:%S") # Returns the current time formatted as Hour:Minute:Second.

    @classmethod # Decorator indicating this method works on the class itself, not an instance.
    def _format_account(cls, account): # Defines a helper method to format the username string.
        if account: # Checks if an account name was actually provided.
            return f"{cls.MAGENTA}@{account}{cls.RESET}" # Returns the account name wrapped in magenta color codes.
        return "" # Returns an empty string if no account name was given.

    @classmethod # Class method decorator.
    def info(cls, msg, account=None): # Defines the method to print informational logs.
        acc = f" {cls._format_account(account)}" if account else "" # Formats the account string if one was provided.
        print(f"{cls.GRAY}[{cls._short_time()}]{cls.RESET} {cls.CYAN}{cls.ICON_INFO} INFO{cls.RESET}   {acc} {cls.WHITE}{msg}{cls.RESET}") # Assembles the colored string and prints it to the standard output.

    @classmethod # Class method decorator.
    def success(cls, msg, account=None): # Defines the method to print success logs.
        acc = f" {cls._format_account(account)}" if account else "" # Formats the account string.
        print(f"{cls.GRAY}[{cls._short_time()}]{cls.RESET} {cls.GREEN}{cls.ICON_SUCCESS} OK{cls.RESET}     {acc} {cls.GREEN}{msg}{cls.RESET}") # Assembles and prints the green success message.

    @classmethod # Class method decorator.
    def warning(cls, msg, account=None): # Defines the method to print warning logs.
        acc = f" {cls._format_account(account)}" if account else "" # Formats the account string.
        print(f"{cls.GRAY}[{cls._short_time()}]{cls.RESET} {cls.YELLOW}{cls.ICON_WARN} WARN{cls.RESET}   {acc} {cls.YELLOW}{msg}{cls.RESET}") # Assembles and prints the yellow warning message.

    @classmethod # Class method decorator.
    def error(cls, msg, account=None): # Defines the method to print error logs.
        acc = f" {cls._format_account(account)}" if account else "" # Formats the account string.
        print(f"{cls.GRAY}[{cls._short_time()}]{cls.RESET} {cls.RED}{cls.ICON_ERROR} ERROR{cls.RESET}  {acc} {cls.RED}{msg}{cls.RESET}") # Assembles and prints the red error message.
    
    @classmethod # Class method decorator.
    def debug(cls, msg, account=None): # Defines the method to print debug logs (less critical background info).
        acc = f" {cls._format_account(account)}" if account else "" # Formats the account string.
        print(f"{cls.GRAY}[{cls._short_time()}] {cls.ICON_DEBUG} DEBUG  {acc} {msg}{cls.RESET}") # Assembles and prints the gray debug message.

    @classmethod # Class method decorator.
    def section(cls, title): # Defines a method to print large separator banners for different phases of the script.
        width = 50 # Sets the width of the separator line.
        print(f"\n{cls.CYAN}{'─' * width}{cls.RESET}") # Prints the top horizontal line.
        print(f"{cls.CYAN}{cls.BOLD}  {cls.ICON_ROCKET} {title.upper()}{cls.RESET}") # Prints the uppercase title with a rocket icon.
        print(f"{cls.CYAN}{'─' * width}{cls.RESET}") # Prints the bottom horizontal line.

    @classmethod # Class method decorator.
    def banner(cls): # Defines a method to print the massive startup ASCII art banner.
        cls._stats["start_time"] = datetime.datetime.now() # Records the exact startup time into the stats dictionary.
        print(f"\n{cls.CYAN}{cls.BOLD}") # Starts formatting with bright bold cyan.
        # Prints the hardcoded ASCII art text logo.
        print(r"""
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║   ██████╗ ██╗    ██╗ ██████╗ ██╗     ██╗                      ║
    ║   ██╔══██╗██║    ██║██╔═══██╗██║     ██║                      ║
    ║   ██████╔╝██║ █╗ ██║██║   ██║██║     ██║                      ║
    ║   ██╔═══╝ ██║███╗██║██║   ██║██║     ██║                      ║
    ║   ██║     ╚███╔███╔╝╚██████╔╝███████╗██║                      ║
    ║   ╚═╝      ╚══╝╚══╝  ╚═════╝ ╚══════╝╚═╝                      ║
    ║                                                               ║
    ║   ░█▀█░█░█░▀█▀░█▀█░░░█▀▄░█▀▀░█▀█░█▀█░█▀▀░▀█▀░█▀▀░█▀▄░        ║
    ║   ░█▀█░█░█░░█░░█░█░░░█▀▄░█▀▀░█▀▀░█░█░▀▀█░░█░░█▀▀░█▀▄░        ║
    ║   ░▀░▀░▀▀▀░░▀░░▀▀▀░░░▀░▀░▀▀▀░▀░░░▀▀▀░▀▀▀░░▀░░▀▀▀░▀░▀░        ║
    ║                                                               ║
    ╠═══════════════════════════════════════════════════════════════╣
    ║  🎬 Instagram Automation Bot  │  v18.0 ATOMIC QUEUE ENGINE    ║
    ║  🔗 moviefarming.com          │  Full Video AI Analysis       ║
    ╚═══════════════════════════════════════════════════════════════╝
        """)
        print(f"{cls.RESET}") # Resets the terminal formatting after the logo.
        print(f"  {cls.GRAY}Started at: {cls._timestamp()}{cls.RESET}") # Prints the startup timestamp underneath the logo.
        print(f"  {cls.GRAY}{'─' * 50}{cls.RESET}\n") # Prints a small divider line before the actual logs begin.

logger = Logger() # Instantiates the Logger class so it can be called throughout the script using 'logger.info', etc.

DRIVER_LOCK = threading.Lock() # Creates a standard thread lock used specifically when initializing the Chrome driver to prevent simultaneous I/O clashes.

# Hardcodes the default Gemini API key directly into the OS environment variables.
os.environ['GEMINI_API_KEY'] = "AIzaSyAuOfDXxSPuyjTp2omXyt51JiZg2u4xc6I"
# Fetches the GEMINI API key from the environment variables into a Python variable for use.
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=GEMINI_API_KEY) # Initializes the official Google GenAI client object with the provided key.

# --- BUG FIX: DIRECTORY ALIGNMENT ---
# Defines the absolute path where all user data (locks, ledgers, cookies) will be stored.
# Fixed to 'data' instead of 'accounts_data' to perfectly match what dashboard.py is expecting.
ACCOUNTS_DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
# Defines the absolute path to the directory containing promotional overlay images.
PROMOTION_IMAGES_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../promotion_images"))

def setup_account_env(username): # Defines a function to create all necessary folders and files for a specific account.
    os.makedirs(ACCOUNTS_DATA_DIR, exist_ok=True) # Ensures the master data directory exists.
    base_dir = os.path.join(ACCOUNTS_DATA_DIR, username) # Constructs the path to the specific user's folder inside the data directory.
    reels_dir = os.path.join(base_dir, "reels") # Constructs the path to where downloaded videos will be stored for this user.
    
    os.makedirs(reels_dir, exist_ok=True) # Physically creates the reels directory on the hard drive if it doesn't exist.
    
    linux_tmp = tempfile.gettempdir() # Asks the OS for the standard temporary directory path (e.g., /tmp on Linux).
    profile_path = os.path.join(linux_tmp, "pwoli_profiles_ig", f"session_{username}") # Constructs a path to store the Chrome browser profile inside the temporary directory.
    os.makedirs(profile_path, exist_ok=True) # Creates the profile directory so Chrome has a place to save caching/cookies.
    
    paths = { # Creates a dictionary containing all the calculated paths for easy access later in the script.
        "base_dir": base_dir, # The user's root data folder.
        "reels_dir": reels_dir, # The user's video storage folder.
        "ledger_file": os.path.join(base_dir, "processed_reels.json"), # The path to the JSON file tracking which videos have already been posted.
        "checkpoint_file": os.path.join(base_dir, "checkpoint.json"), # The path to the file tracking the last specific ID processed.
        "cookies_file": os.path.join(base_dir, "cookies.txt"), # The path to the file where yt-dlp saves browser cookies for downloading.
        "profile_path": profile_path # The path to the Chrome profile.
    }
    return paths # Returns the completed dictionary of paths to the caller.

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__)) # Calculates the absolute directory path where this bot.py script is located.
SELECTORS_FILE = os.path.join(SCRIPT_DIR, "selectors.json") # Constructs the path to the JSON file containing website DOM selector XPaths.

SELECTORS = {} # Initializes an empty dictionary to hold the loaded selectors.
if os.path.exists(SELECTORS_FILE): # Checks if the selector JSON file exists on the hard drive.
    try: # Starts a try block to safely read and parse the file.
        with open(SELECTORS_FILE, 'r') as f: # Opens the selector file in read mode.
            SELECTORS = json.load(f) # Parses the JSON text into the SELECTORS dictionary.
        logger.info(f"Loaded selectors from config: {SELECTORS_FILE}") # Logs a success message indicating selectors are loaded.
    except Exception as e: # Catches any errors during JSON parsing or file reading.
        logger.error(f"Error loading selectors: {e}") # Logs an error message if loading fails.

def wait_for_element(driver, selector_list, timeout=10, clickable=False): # Defines a robust function to wait for a webpage element to appear, trying multiple fallback selectors.
    """Iterates through an array of XPaths until one works.""" # Docstring.
    if not isinstance(selector_list, list): # Checks if the provided selector is a single string instead of a list.
        selector_list = [selector_list] # Wraps the single string in a list so the loop code below works uniformly.
        
    for sel in selector_list: # Loops through every selector provided in the list (primary, then fallbacks).
        if not sel:  # If the selector string is empty or None...
            continue # Skip to the next one.
        try: # Try block to attempt finding the element with Selenium.
            if clickable: # Checks if the caller specifically needs the element to be interactive (not just visible).
                element = WebDriverWait(driver, timeout).until(EC.element_to_be_clickable((By.XPATH, sel))) # Tells Selenium to wait up to X seconds for the element to exist AND be clickable.
            else: # If interactivity isn't required...
                element = WebDriverWait(driver, timeout).until(EC.presence_of_element_located((By.XPATH, sel))) # Tells Selenium to wait up to X seconds just for the element to exist in the HTML DOM.
            return element # If successfully found, return the Selenium WebElement object immediately.
        except Exception: # If the wait times out or the selector is bad...
            continue # Suppress the error and try the next fallback selector in the list.
            
    # If the loop finishes and no selector worked...
    raise TimeoutException(f"Element not found using fallbacks: {selector_list}") # Raise a critical Selenium TimeoutException so the caller knows the page didn't load as expected.

def find_elements(context, selector_list): # Defines a non-blocking function to instantly check if an array of elements exist on the page right now.
    """Iterates through an array of XPaths and returns a list of elements if found.""" # Docstring.
    if not isinstance(selector_list, list): # Checks if the input is a single string instead of a list.
        selector_list = [selector_list] # Converts it into a list.
        
    for sel in selector_list: # Loops through the provided selectors.
        if not sel:  # If the selector is empty...
            continue # Skip it.
        try: # Try block.
            elements = context.find_elements(By.XPATH, sel) # Asks Selenium to find ALL elements matching this XPath instantly (no waiting).
            if elements: # If the list returned is not empty (elements were found)...
                return elements # Return the list of elements immediately.
        except Exception: # If finding elements threw an error...
            continue # Skip and try the next selector.
            
    return [] # If no selectors matched anything, return an empty list.

TMDB_API_KEY = "9b92d50baa23664db9f1455d0bbc74fc" # Hardcoded API key for The Movie Database (TMDB).
TMDB_BASE = "https://api.themoviedb.org/3" # Base URL for TMDB API requests.

def is_global_interaction_active(): # Defines a function to check if ANY account is currently being controlled manually by a human via the dashboard.
    """Checks if ANY account currently has a user interacting with it.""" # Docstring.
    try: # Try block.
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
    if os.path.exists(flag_path): # Checks if the flag exists.
        try: # Try block.
            with open(flag_path, 'r') as f: # Opens the flag file in read mode.
                last_click = float(f.read().strip()) # Reads the file, removes whitespace, and converts the text into a float representing a UNIX timestamp.
            if time.time() - last_click < 90: # Checks if the timestamp is less than 90 seconds old (the dashboard updates it every time the user clicks).
                return True # Return True, the user is actively engaged.
        except: pass # Ignore read errors.
    return False # Default to False.

def check_interaction_pause(account_name): # Defines a function that pauses the script's execution continuously while the user is manually interacting.
    if not account_name: # Guard clause.
        return # Exit.
        
    flag_path = os.path.join(ACCOUNTS_DATA_DIR, account_name, "interaction.flag") # Path to flag.
    
    first_pause_msg = True # Boolean tracker to ensure we only print the "Paused" warning once to the terminal.
    while True: # Infinite loop that runs until interaction ceases.
        if os.path.exists(flag_path): # Checks if the flag exists.
            try: # Try block.
                with open(flag_path, 'r') as f: # Opens the flag file.
                    last_click = float(f.read().strip()) # Reads the last interaction timestamp.
                
                remaining = 60 - (time.time() - last_click) # Calculates how many seconds are left in the 60-second idle timer.
                
                if remaining > 0: # If there is still time remaining (user is still active)...
                    if first_pause_msg: # If we haven't printed the warning yet...
                        logger.warning(f"⚡ USER INTERACTION DETECTED! Pausing automation for 60s...", account=account_name) # Print warning.
                        first_pause_msg = False # Flip the tracker so we don't spam the terminal.
                    time.sleep(1)  # Sleep for 1 second, then restart the loop to check the timer again.
                    continue # Loop back to the top.
                else: # If the timer expired (user hasn't clicked in 60 seconds)...
                    os.remove(flag_path) # Delete the flag file.
                    logger.success("Interaction timer expired. Resuming automation...", account=account_name) # Log that automation is taking back control.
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

# --- BUG FIX: OS-LEVEL FCNTL QUEUE LOCKING ---
class ChromeEngineLock: # Defines the class responsible for ensuring only one Chrome browser opens at a time across the entire OS.
    def __init__(self, username): # Initialization method called when the lock is created.
        os.makedirs(ACCOUNTS_DATA_DIR, exist_ok=True) # Ensures the master data directory exists.
        self.lock_file_path = os.path.join(ACCOUNTS_DATA_DIR, "engine.lock") # Defines the path to the physical lock file.
        self.owner_file_path = os.path.join(ACCOUNTS_DATA_DIR, "engine_owner.txt") # Defines the path to the file indicating the current owner username.
        self.username = username # Stores the requesting user's name.
        self.fd = None # Initializes the file descriptor variable to None.

    def __enter__(self): # Method called when entering a 'with' context block (e.g., 'with ChromeEngineLock(user):').
        logger.info("Awaiting Chrome Engine availability (Global OS Queue)...", account=self.username) # Logs that the bot is waiting its turn.
        
        if not os.path.exists(self.lock_file_path): # Checks if the physical lock file exists on the hard drive.
            try:  # Try block.
                open(self.lock_file_path, 'a').close() # Creates an empty file using 'append' mode so it doesn't overwrite anything if it mysteriously appeared.
            except Exception:  # Catch errors.
                pass # Ignore.
            
        self.fd = open(self.lock_file_path, 'w') # Opens the file descriptor for the lock file in write mode. This remains open while the lock is held.
        
        while True: # Infinite loop that runs until the lock is successfully acquired.
            # 1. Global Interaction Override
            while is_global_interaction_active(): # Checks if ANY human is currently controlling ANY bot in the dashboard.
                time.sleep(2) # Sleeps to wait for them to finish before trying to steal focus.
                
            try: # Try block to attempt locking the file descriptor via the Operating System.
                # ATOMIC OS-LEVEL LOCK: This is the magic. fcntl asks the Linux kernel to lock this file exclusively.
                # LOCK_NB means "Non-Blocking". If another process has the lock, this throws an error immediately instead of freezing.
                # If the Python process crashes or gets killed, the OS *automatically* drops this lock instantly. No stale locks ever.
                fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB) 
                
                # Double-check global interaction immediately after locking to ensure a human didn't start clicking in the 1ms gap.
                if is_global_interaction_active(): 
                    fcntl.flock(self.fd, fcntl.LOCK_UN) # If they did, unlock the file immediately.
                    time.sleep(2) # Wait.
                    continue # Loop back to the top and wait again.
                    
                # We officially own the lock!
                with open(self.owner_file_path, "w") as f:  # Open the owner tracking text file.
                    f.write(self.username) # Write this bot's username into it so the Dashboard knows who is rendering.
                
                # --- ENFORCE SINGLE CHROMEDRIVER RULE ---
                try: # Try block.
                    # As a final safety measure, forcefully kill any lingering rogue Chrome processes left behind by a previous crash before starting ours.
                    subprocess.run(["pkill", "-9", "-f", "chrome"], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
                    subprocess.run(["pkill", "-9", "-f", "chromedriver"], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
                except Exception: # Catch errors.
                    pass # Ignore.

                logger.success("Chrome Engine exclusively locked for this node.", account=self.username) # Log success.
                return self # Return the acquired lock instance to the 'with' block, allowing the bot logic to proceed.
                
            except (BlockingIOError, OSError): # If fcntl throws an error, it means another bot process holds the lock right now.
                # Lock is currently held by another Python process
                time.sleep(4) # Wait 4 seconds, then loop back and try to grab it again.
                
    def __exit__(self, exc_type, exc_val, exc_tb): # Method called when exiting the 'with' context block (either successfully or due to an exception).
        try: # Try block.
            # Kill Chrome explicitly upon exit to free RAM instantly, preventing zombie browsers from stacking up.
            subprocess.run(["pkill", "-9", "-f", "chrome"], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
            subprocess.run(["pkill", "-9", "-f", "chromedriver"], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
        except Exception: # Catch errors.
            pass # Ignore.
            
        if self.fd: # Checks if the file descriptor was actually opened.
            try: # Try block.
                # Release lock
                if os.path.exists(self.owner_file_path): # Checks if the owner tracking file exists.
                    with open(self.owner_file_path, 'r') as f: # Opens it to read.
                        owner = f.read().strip() # Reads the owner string.
                    if owner == self.username: # Checks if WE are still the designated owner.
                        os.remove(self.owner_file_path) # Deletes the owner file so the dashboard shows the engine as FREE.
                
                fcntl.flock(self.fd, fcntl.LOCK_UN) # Asks the Linux kernel to officially unlock the file descriptor.
                self.fd.close() # Closes the file descriptor, releasing the system resource.
                logger.info("Chrome Engine released for next node in queue.", account=self.username) # Logs that the next bot can now run.
            except Exception: # Catch errors during unlock.
                pass # Ignore.

def pause_for_error_resolution(account_name): # Defines a function to freeze the bot if a critical error occurs (like a missing HTML element).
    flag_path = os.path.join(ACCOUNTS_DATA_DIR, account_name, "interaction.flag") # Constructs path to the interaction flag.
    
    if os.path.exists(flag_path): # Checks if the human caused the error (e.g., they clicked something that broke the script's logic).
        logger.warning("Error triggered during Manual Takeover. Keeping browser alive until you finish.", account=account_name) # Logs a warning.
        check_interaction_pause(account_name) # Calls the pause loop, freezing the script while keeping the browser open so the human can fix whatever they broke.
        logger.info("Manual task complete. Resetting worker state...", account=account_name) # Logs when the human finishes.
        return # Exits the function, allowing the bot to try recovering.

    logger.error(f"🚨 CRITICAL ERROR PAUSE! Fix the issue in the Live Preview tab, then click 'Resume' in Dashboard.", account=account_name) # If the bot broke on its own, logs a loud critical error alerting the user.
    
    resume_flag = os.path.join(ACCOUNTS_DATA_DIR, account_name, "resume.flag") # Path to the specific flag the dashboard creates when the "Resume" button is clicked.
    status_path = os.path.join(ACCOUNTS_DATA_DIR, account_name, "status.txt") # Path to the text file read by the dashboard to determine UI color.
    
    try: # Try block.
        with open(status_path, "w") as f: # Opens the status file.
            f.write("ERROR_PAUSED") # Writes the exact string the dashboard looks for to turn the UI red.
    except Exception: # Catch errors.
        pass # Ignore.
    
    while True: # Infinite loop to permanently freeze the thread until the user intervenes.
        if os.path.exists(flag_path): # If the user clicks into the browser via the dashboard...
            check_interaction_pause(account_name) # Pause the timer loop and wait for them to finish interacting.
            
        if os.path.exists(resume_flag): # If the user clicked the specific "Resume" button in the dashboard UI...
            try: # Try block.
                os.remove(resume_flag) # Delete the resume flag to acknowledge it.
            except Exception: # Catch errors.
                pass # Ignore.
            try: # Try block.
                os.remove(status_path) # Delete the error status file so the dashboard UI goes back to normal color.
            except Exception: # Catch errors.
                pass # Ignore.
            logger.success("Resume signal received! Re-entering queue...", account=account_name) # Log that the user told us to continue.
            break # Break out of the infinite freeze loop.
        time.sleep(2) # Sleep for 2 seconds before checking the flags again to save CPU.

def smart_sleep(seconds, account_name): # Defines a custom sleep function used between video uploads.
    logger.info(f"RAM SAVED. Safely sleeping for {int(seconds)}s. (Click 'Deploy' or 'Force' to override)", account=account_name) # Logs the sleep duration.
    flag_file = os.path.join(ACCOUNTS_DATA_DIR, account_name, "force_run.flag") # Path to the specific flag created by the dashboard "Force Wake" button.
    
    for _ in range(int(seconds)): # Loops sequentially for every single second requested.
        if os.path.exists(flag_file): # Checks the disk every second to see if the user pushed the Wake button.
            try: # Try block.
                os.remove(flag_file) # Deletes the wake flag to acknowledge it.
            except Exception: # Catch errors.
                pass # Ignore.
            logger.warning("⚡ MANUAL OVERRIDE DETECTED! Waking up immediately...", account=account_name) # Logs that the sleep was interrupted.
            break # Breaks out of the sleep loop instantly, continuing execution.
        time.sleep(1) # Sleeps exactly 1 second.

def slugify(text): # Defines a helper function to convert standard text into a URL-friendly "slug" (e.g., "The Movie!" -> "the-movie").
    text = text.lower().strip() # Converts to lowercase and removes leading/trailing whitespace.
    text = re.sub(r'[^a-z0-9]+', '-', text) # Uses regex to replace any character that is NOT a lowercase letter or number with a hyphen.
    text = re.sub(r'-+', '-', text).strip('-') # Replaces multiple consecutive hyphens with a single hyphen, and strips hyphens from the very ends.
    return text # Returns the clean slug string.

def search_tmdb_movie(title): # Defines a function to query The Movie Database API to find the official ID and Slug for a movie/show.
    if not title or title.strip().lower() in ('unknown', 'n/a', ''): # Guard clause: if the title is blank or invalid...
        return None, None, None # Return empty values immediately.
    try: # Try block for network requests.
        # Queries the TMDB API 'movie' search endpoint with the provided title.
        url = f"{TMDB_BASE}/search/movie?api_key={TMDB_API_KEY}&query={requests.utils.quote(title)}&page=1"
        resp = requests.get(url, timeout=8) # Makes the GET request with an 8-second timeout.
        if resp.status_code == 200: # Checks if the HTTP request was successful.
            results = resp.json().get('results',[]) # Parses the JSON and extracts the 'results' array.
            if results: # If the array isn't empty (we found a match)...
                top = results[0] # Grab the very first result (most relevant).
                tmdb_id = top.get('id') # Extract the numerical TMDB ID.
                raw_title = top.get('title') or title # Extract the official string title.
                slug = slugify(raw_title) + '-watch-online-free' # Convert the title to a slug and append our SEO keyword string.
                return 'movie', slug, tmdb_id # Return the media type, the custom SEO slug, and the official ID.
                
        # If the movie search failed or found nothing, tries searching the 'tv' show endpoint instead.
        url = f"{TMDB_BASE}/search/tv?api_key={TMDB_API_KEY}&query={requests.utils.quote(title)}&page=1"
        resp = requests.get(url, timeout=8) # Makes the request.
        if resp.status_code == 200: # Checks success.
            results = resp.json().get('results',[]) # Parses results.
            if results: # If a TV show match was found...
                top = results[0] # Grabs the top result.
                tmdb_id = top.get('id') # Extracts ID.
                raw_title = top.get('name') or title # Extracts name (TV shows use 'name', movies use 'title').
                slug = slugify(raw_title) + '-watch-online-free' # Converts to SEO slug.
                return 'tv', slug, tmdb_id # Returns tuple.
    except Exception as e: # Catches network timeouts or parsing errors.
        logger.warning(f"TMDB search failed for '{title}': {e}") # Logs the warning.
    return None, None, None # If all attempts fail, returns empty values.

def build_moviefarming_url(title): # Defines a function to construct the final promotional URL to insert into captions.
    media_type, slug, tmdb_id = search_tmdb_movie(title) # Calls the TMDB search function to get the verified data.
    if media_type and slug and tmdb_id: # If all required pieces were successfully found...
        return f"https://moviefarming.com/{media_type}/{slug}/{tmdb_id}" # Constructs and returns the exact URL path expected by the moviefarming frontend.
    return "https://moviefarming.com" # If the search failed, fallback to returning the generic homepage URL.

def wait_for_files_active(files): # Defines a function that pauses execution while Google's servers process a video file for AI analysis.
    logger.info("Waiting for video processing on Google Servers...") # Logs the start of the wait.
    for file_info in files: # Loops through the list of file objects uploaded to Gemini.
        file_name = file_info.name # Extracts the Google-assigned filename string.
        file = client.files.get(name=file_name) # Queries the Gemini API to get the current status of that specific file.
        wait_time = random.uniform(8, 15) # Calculates a somewhat random baseline wait time to feed into the progress bar.
        with tqdm(total=wait_time, unit="s", desc="AI Processing", bar_format="{desc}:{percentage:3.0f}%|{bar}| {n_fmt}/{total_fmt}[{elapsed}<{remaining}]") as progress_bar: # Initializes a visual progress bar in the terminal.
            while file.state.name == "PROCESSING": # Loops as long as Google reports the file state as "PROCESSING".
                time.sleep(2) # Sleeps for 2 seconds.
                progress_bar.update(2) # Advances the visual progress bar by 2 units.
                file = client.files.get(name=file_name) # Re-queries the Gemini API to check the state again.
            if file.state.name != "ACTIVE": # After the loop breaks, checks if the final state is NOT "ACTIVE".
                raise Exception(f"File {file.name} failed to process: {file.state.name}") # Throws a critical error if Google failed to process the video (e.g., corrupt file).
    logger.success("...Video fully digested by AI.") # Logs that the video is ready for analysis.

def generate_caption(video_path, custom_prompt=None, username=None): # Defines the massive function responsible for feeding a video to Gemini and parsing the resulting viral caption.
    logger.info("Generating caption with Gemini 3.1 Flash-Lite (Full Video AI)...", account=username) # Logs start.
    
    uploaded_files = [] # Initializes an empty list to track files uploaded to Google so we can delete them later to save space.
    
    try: # Try block to catch AI generation errors safely.
        logger.info(f"Uploading entire video {os.path.basename(video_path)} directly to Gemini API...", account=username) # Logs upload start.
        video_file = client.files.upload(file=video_path) # Calls the Gemini API to physically upload the local .mp4 file to Google's servers.
        uploaded_files.append(video_file) # Adds the returned file object to our tracking list.
        
        wait_for_files_active(uploaded_files) # Calls the wait function, freezing here until Google finishes digesting the video.

        # This massive string is the highly engineered default system prompt that tricks Gemini into writing ruthless, viral, Gen-Z styled manipulative copy without sounding like a corporate AI.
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
"""

        prompt_text = custom_prompt if custom_prompt else default_prompt # Uses the user's custom prompt from config.json if one exists, otherwise falls back to the default one above.
        
        # This string is forcefully appended to the end of the prompt to stop Gemini's new reasoning models from outputting their inner monologue text into the final caption.
        enforced_prompt = f"""{prompt_text}

🛑 CRITICAL INSTRUCTION 🛑
You MUST output ONLY the final caption text. 
DO NOT output your thinking process.
DO NOT output labels like "Line 1:", "Debate Trap:", "Scene Story:", "Dots:", or "Tags:".
DO NOT use bullet points or asterisks for the lines.
Just output the raw text of the caption exactly as it should be pasted into Instagram.
The LAST LINE must still be exactly: MOVIE_TITLE:[exact movie name]
"""

        logger.info("Triggering AI High-Level Thinking...", account=username) # Logs the start of generation.
        response = client.models.generate_content( # Makes the actual API call to Gemini to generate text based on the video.
            model="gemini-3.1-flash-lite", # Specifies the exact AI model version to use.
            contents=[video_file, enforced_prompt], # Passes an array containing both the processed video file and the text instructions.
            config=types.GenerateContentConfig( # Sets the configuration object.
                temperature=random.uniform(0.85, 1.2), # Randomizes the temperature (creativity) slightly every time so captions don't sound repetitive.
                top_p=0.95, # Nucleus sampling limit.
                top_k=40, # Top-k sampling limit.
                max_output_tokens=1500, # Hard limit on how long the output can be to prevent runaway costs.
                response_mime_type="text/plain", # Asks for plain text output (not JSON).
                thinking_config=types.ThinkingConfig(thinking_level="high") # Explicitly turns on the new "high-level thinking" reasoning engine for better psychological manipulation.
            )
        )
        
        raw_response = response.text.strip() # Extracts the raw text string from the API response object and removes outer whitespace.
        
        # Despite our instructions, Gemini 3.1 sometimes still embeds its thought process in XML-like <|channel> tags. This regex brutally strips them out.
        raw_response = re.sub(r'<\|channel>thought.*?<channel\|>', '', raw_response, flags=re.DOTALL).strip() 
        
        logger.debug(f"Raw AI response (first 200 chars): {raw_response[:200]}", account=username) # Logs a snippet of the raw response for debugging.

        lines = raw_response.split("\n") # Splits the text into an array of individual lines.
        cleaned_lines = [] # Initializes an empty list to hold the lines we actually want to keep.
        
        # A tuple containing common "polite bot" phrases and markdown labels we absolutely do not want pasted into Instagram.
        bad_starts = (
            "okay", "here is", "here's", "sure,", "caption:", "certainly", "of course",
            "line 1", "line 2", "line 3", "line 4", "line 5", "line 6", "line 7", "line 8", "line 9", "line 10",
            "* line", "**line", "[line", "debate trap", "scene story", "dual cta", "invisible seo", "tags:",
            "movie:", "actors:", "plot context:", "a series of images", "paranoid gen z"
        )
        
        for line in lines: # Loops through every line returned by the AI.
            original_clean = line.strip() # Strips whitespace from the line.
            if not original_clean: # If the line is totally empty...
                cleaned_lines.append("") # Keep the blank line (to preserve spacing) and continue.
                continue
                
            l_lower = original_clean.lower().replace("*", "").strip() # Creates a lowercase version stripped of markdown asterisks for matching.
            
            if l_lower.startswith(bad_starts): # Checks if the line starts with any of the forbidden "polite bot" phrases.
                continue # If it does, skip this line entirely (deleting it from the final caption).
                
            # Uses regex to aggressively strip out remaining bolded markdown labels (e.g., "**Debate Trap:**") from the start of lines.
            clean_line = re.sub(r'(?i)^(\*?\*?line\s*\d+.*?:|\*?\*?debate trap.*?:|\*?\*?scene story.*?:|\*?\*?dual cta.*?:|\*?\*?seo rant.*?:|\*?\*?tags.*?:)\s*\**', '', original_clean).strip()
            
            if clean_line.startswith('"') and clean_line.endswith('"'): # Checks if the AI wrapped the entire line in unnecessary quotes.
                clean_line = clean_line[1:-1].strip() # Slices the string to remove the first and last characters (the quotes).
                
            if clean_line: # If there is still text left after all the cleaning...
                cleaned_lines.append(clean_line) # Add it to our final array.
                
        final_caption = "\n".join(cleaned_lines).strip() # Joins the cleaned array back into a single multi-line string.

        movie_title = None # Initializes the variable to hold the extracted movie name.
        match = re.search(r'MOVIE_TITLE:\s*(.+)', final_caption, re.IGNORECASE) # Uses regex to find the exact line matching "MOVIE_TITLE: [name]".
        if match: # If the regex found the tag...
            movie_title = match.group(1).strip() # Extract the text inside the capture group (the actual name).
            final_caption = re.sub(r'\nMOVIE_TITLE:\s*.+', '', final_caption).strip() # Use regex to delete the entire MOVIE_TITLE line from the final caption so it doesn't get posted to Instagram.
            logger.info(f"Extracted movie title: '{movie_title}'", account=username) # Log the extracted name.
        else: # If the primary tag wasn't found (AI hallucinated).
            match2 = re.search(r'Movie:\s*([^\n]+)', final_caption, re.IGNORECASE) # Try a fallback regex looking for "Movie: [name]".
            if match2: # If the fallback found it...
                movie_title = match2.group(1).strip() # Extract name.
                movie_title = re.sub(r'\s*\(\d{4}\)', '', movie_title).strip() # Use regex to strip out release years (e.g., "Matrix (1999)" -> "Matrix") to improve TMDB search accuracy.
                logger.info(f"Extracted movie title (fallback): '{movie_title}'", account=username) # Log the fallback extraction.

        mf_url = None # Initialize variable for the final promotional link.
        if movie_title: # If we successfully got a movie title...
            logger.info(f"Looking up '{movie_title}' on TMDB...", account=username) # Log search.
            mf_url = build_moviefarming_url(movie_title) # Call the TMDB builder function to get the exact link.
            logger.success(f"MovieFarming URL: {mf_url}", account=username) # Log the result.
        else: # If no title could be found at all...
            logger.warning("Could not extract movie title from AI response. Using generic URL.", account=username) # Warn user.
            mf_url = "https://moviefarming.com" # Use the root URL as a fallback.

        # Replaces instances of old domain names in the AI's output with the newly generated deep-link URL.
        final_caption = re.sub(r'pwolimovies\.vercel\.app', mf_url, final_caption, flags=re.IGNORECASE)
        final_caption = re.sub(r'pwolimovies\.com', mf_url, final_caption, flags=re.IGNORECASE)
        
        if 'moviefarming.com' not in final_caption: # Safety check: If the AI completely forgot to include a link to the site in the copy...
            final_caption = final_caption.rstrip() + f"\n.\n🎬 Watch FREE in 4K → {mf_url}" # Forcefully append a clear Call To Action and link to the very bottom.

        logger.success(f"Final caption ({len(final_caption)} chars): {final_caption[:120]}...", account=username) # Log success and preview the first 120 characters.
        return final_caption # Return the finished, cleaned, linked caption text back to the bot.

    except Exception as e: # Catches any errors during AI generation (e.g., API limits, network disconnects).
        logger.error(f"Caption generation failed: {e}", account=username) # Logs the error.
        # Defines a pre-written, highly engaging fallback caption to use so the upload doesn't fail completely.
        fallback = (
            "this scene actually broke me 💀\n"
            ".\n"
            "Full 4K version is free on the secret archive — no ads, no signup.\n"
            "⬇️ Link in bio → moviefarming.com\n"
            ".\n"
            "#movies #viral #fyp #freestream #4k #cinema"
        )
        logger.warning("Using fallback caption.", account=username) # Logs that we are using the fallback.
        return fallback # Returns the hardcoded fallback text.
    finally: # This block always executes after the try/except, ensuring cleanup happens regardless of success or failure.
        for file_info in uploaded_files: # Loops through all tracked files uploaded to Google Gemini.
            try: # Try block.
                client.files.delete(name=file_info.name) # Makes an API call to delete the video file from Google's servers, preventing the account from running out of storage quota.
            except Exception: # Catch deletion errors.
                pass # Ignore.

def get_video_info(input_path): # Defines a function that uses FFprobe to extract technical metadata from a video file.
    cmd = [ # Assembles the bash command array.
        FFPROBE_BIN,  # The path to the ffprobe executable.
        "-v", "error",  # Suppresses all output except hard errors to make parsing easier.
        "-select_streams", "v:0",  # Tells it to only analyze the very first video stream in the file (ignoring audio).
        "-show_entries", "stream=width,height,r_frame_rate,duration,bit_rate",  # Specifies exactly which metadata fields we want.
        "-of", "json",  # Tells ffprobe to output the result as a JSON string.
        input_path # The file to analyze.
    ]
    try: # Try block.
        result = subprocess.run(cmd, capture_output=True, text=True, check=True) # Runs the command synchronously, capturing stdout as text. Throws an error if the command fails.
        info = json.loads(result.stdout) # Parses the captured JSON string into a Python dictionary.
        stream = info['streams'][0] # Extracts the dictionary specifically for the video stream.
        return stream # Returns the metadata dictionary.
    except Exception as e: # Catch errors (e.g., file doesn't exist, corrupted header).
        logger.error(f"Error getting video info: {e}") # Log error.
        return None # Return None to indicate failure.

def validate_video_integrity(input_path): # Defines a function that acts as a robust QA check to ensure a downloaded video is actually playable and not a corrupted 0-byte file.
    logger.info(f"Running robust video integrity test on {os.path.basename(input_path)}...") # Logs start.
    
    if not os.path.exists(input_path): # Checks if the file is physically missing from the drive.
        logger.error("Integrity Test Failed: File does not exist.") # Log error.
        return False # Fail the test.
        
    info = get_video_info(input_path) # Calls the helper function to get metadata.
    if not info: # If get_video_info returned None (FFprobe couldn't read the file)...
        logger.error("Integrity Test Failed: FFprobe could not read video stream (corrupted file).") # Log error.
        return False # Fail the test.
    
    width = info.get('width', 0) # Extracts width, defaulting to 0.
    height = info.get('height', 0) # Extracts height, defaulting to 0.
    duration_str = info.get('duration', '0') # Extracts duration string, defaulting to '0'.
    
    try: # Try block to safely parse the duration.
        duration = float(duration_str) # Converts the duration string to a decimal float.
    except Exception: # Catch parsing errors.
        duration = 0.0 # Default to 0.

    # Sanity check: Video must have a width and height greater than 0.
    if not width or not height or int(width) <= 0 or int(height) <= 0:
        logger.error(f"Integrity Test Failed: Invalid dimensions {width}x{height}.") # Log error.
        return False # Fail.
    
    # Sanity check: Video must have a measurable duration.
    if duration <= 0:
        logger.error("Integrity Test Failed: Duration is 0 or unreadable.") # Log error.
        return False # Fail.
    
    file_size = os.path.getsize(input_path) # Asks the OS for the file size in bytes.
    if file_size < 100 * 1024: # Sanity check: Real videos should never be smaller than 100 Kilobytes.
        logger.error(f"Integrity Test Failed: File size too small ({file_size / 1024:.2f} KB). Likely a broken download.") # Log error.
        return False # Fail.
        
    logger.success(f"Integrity Test Passed: {width}x{height}, {duration:.2f}s, {file_size / 1024 / 1024:.2f} MB") # Log the verified stats.
    return True # Return True, the file is safe to upload.

def process_video_ffmpeg(input_path): # Defines a function to run the video through FFmpeg to strip metadata, apply filters, and attach watermarks to bypass Instagram duplicate detection.
    logger.info(f"Processing video: {input_path}") # Log start.
    
    if not validate_video_integrity(input_path): # Runs the raw downloaded file through the integrity check before wasting CPU processing it.
        logger.error("FATAL: Raw downloaded video failed integrity test. Deleting corrupted file.") # Log failure.
        try:  # Try block.
            os.remove(input_path) # Delete the broken file to save disk space.
        except:  # Catch delete errors.
            pass # Ignore.
        return None # Return None to signal the main loop to skip this reel.
    
    if not os.path.exists(PROMOTION_IMAGES_DIR): # Checks if the folder for promotional images exists.
        try: # Try block.
            os.makedirs(PROMOTION_IMAGES_DIR) # Creates the folder.
        except Exception as e: # Catch errors.
            logger.error(f"Failed to create promotion dir: {e}") # Log error.

    promo_image = None # Initializes the variable for the watermark image path.
    if os.path.exists(PROMOTION_IMAGES_DIR): # If the folder exists...
        images = [f for f in os.listdir(PROMOTION_IMAGES_DIR) if f.lower().endswith(('.jpg', '.jpeg', '.png'))] # Lists all files in the directory that end with image extensions.
        if images: # If at least one image was found...
            promo_image = os.path.join(PROMOTION_IMAGES_DIR, random.choice(images)) # Picks one randomly and stores the full path.
            logger.info(f"Selected promo image: {os.path.basename(promo_image)}") # Log the selection.
    
    if not promo_image: # If no images were found...
        logger.warning("No promo image found. Applying only audio/visual filters.") # Log that we are skipping the watermark phase.
    
    output_path = os.path.splitext(input_path)[0] + "_processed.mp4" # Constructs a new filename for the processed output (e.g., video_processed.mp4).
    
    info = get_video_info(input_path) # Gets the metadata of the video.
    width = info.get('width') # Extracts the specific width.
    height = info.get('height') # Extracts the specific height.
    
    cmd = [FFMPEG_BIN, "-y", "-i", input_path] # Initializes the FFmpeg command array. '-y' overwrites existing files, '-i' specifies the input file.
    filter_complex = [] # Initializes an empty list to build the complex FFmpeg filter chain.
    
    # Builds the primary visual filter: Forces 30 FPS, increases color saturation by 30%, contrast by 10%, and brightness slightly. Bypasses simple MD5 hash duplicate checkers.
    filter_complex.append(f"[0:v]fps=30,eq=saturation=1.3:contrast=1.1:brightness=0.02[v_main]")
    # Builds the primary audio filter: Increases pitch slightly (asetrate), speeds up audio slightly to match (atempo), and boosts volume by 5%. Bypasses audio fingerprinting.
    filter_complex.append(f"[0:a]asetrate=44100*1.03,atempo=1/1.03,volume=1.05[a_main]")
    
    if promo_image: # If we have a promotional image to append...
        cmd.extend(["-loop", "1", "-t", "3", "-i", promo_image]) # Adds the image as a second input to FFmpeg, looping it for exactly 3 seconds.
        # Scales and crops the static image to perfectly match the exact pixel dimensions of the main video, forcing correct aspect ratios.
        filter_complex.append(f"[1:v]fps=30,scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},setsar=1[v_promo]")
        # Generates 3 seconds of total silence to act as the audio track for the static image.
        filter_complex.append(f"anullsrc=r=44100:cl=stereo:d=3[a_promo]")
        # Concatenates (stitches together) the main video+audio and the promo video+audio into one seamless output stream.
        filter_complex.append(f"[v_main][a_main][v_promo][a_promo]concat=n=2:v=1:a=1:unsafe=1[outv][outa]")
        
        cmd.extend([ # Extends the command array to apply the filter and map the final outputs.
            "-filter_complex", ";".join(filter_complex), # Joins all the individual filter strings with semicolons into one massive filter argument.
            "-map", "[outv]", "-map", "[outa]" # Tells FFmpeg to write the stitched video and audio streams to the final file.
        ])
    else: # If no promo image exists...
        cmd.extend([ # Extends the command array with just the visual/audio tweaks.
            "-filter_complex", ";".join(filter_complex), # Joins the basic filters.
            "-map", "[v_main]", "-map", "[a_main]" # Maps the modified main streams directly to the output.
        ])
        
    cmd.extend([ # Extends the command array with the final encoding parameters.
        "-c:v", "libx264",  # Uses the highly compatible H.264 video codec.
        "-preset", "ultrafast",  # Tells the encoder to sacrifice compression efficiency for maximum processing speed (critical on Android/ARM).
        "-crf", "26",  # Sets the Constant Rate Factor (quality). 26 is lower quality but smaller file size and faster to encode.
        "-threads", "2",  # Limits FFmpeg to using only 2 CPU threads so it doesn't overheat the Android phone or starve other bots.
        "-c:a", "aac", "-b:a", "128k", # Uses the AAC audio codec locked at 128kbps.
        "-vsync", "2", # Handles variable framerate conversion safely.
        output_path # The destination path.
    ])
    
    logger.debug(f"Running ffmpeg with command: {' '.join(cmd)}") # Logs the exact raw command string for debugging.
    try: # Try block.
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)  # Executes FFmpeg synchronously, suppressing its massive console output.
        
        if not validate_video_integrity(output_path): # Runs the newly generated output file through the rigorous integrity test.
            logger.error("FATAL: Processed video failed integrity test. FFmpeg encoding error.") # Log error.
            try:  # Try block.
                os.remove(output_path) # Delete the broken output.
            except:  # Catch errors.
                pass # Ignore.
            return None # Return None to skip.
            
        try:  # Try block.
            os.remove(input_path) # If successful, delete the original RAW downloaded file to save hard drive space.
        except:  # Catch errors.
            pass # Ignore.
            
        logger.success(f"Processing complete: {output_path}") # Log success.
        return output_path # Return the path to the newly processed file.
        
    except subprocess.CalledProcessError as e: # Catch errors if FFmpeg crashes or fails.
        logger.error(f"FFmpeg failed with error code {e.returncode}!") # Log error code.
        return None # Return None.

def human_type(element, text, min_delay=0.05, max_delay=0.15, account=None): # Defines a helper function to simulate a human typing on a physical keyboard.
    for char in text: # Loops through every single character in the provided string.
        check_interaction_pause(account) # Checks if a real human intervened via the dashboard and pauses if necessary.
        element.send_keys(char) # Sends the single character keystroke to the browser element.
        time.sleep(random.uniform(min_delay, max_delay)) # Sleeps for a random micro-delay between strokes, mimicking human typing cadence to bypass bot-detectors.

def human_warmup_scroll(driver, max_time_seconds=120, account=None): # Defines a function that idly scrolls the Instagram Reels feed to build algorithmic "Trust Score" for the account.
    logger.info(f"🧠 WARMUP: Watching Reels for {max_time_seconds//60} minutes to build Trust Score...", account=account) # Log start.
    try: # Try block.
        driver.get("https://www.instagram.com/reels/") # Navigates the browser directly to the Reels feed.
        dyn_sleep(6, account=account) # Sleeps dynamically to let the initial payload and videos load.
        
        start_time = time.time() # Records the exact UNIX timestamp when the scrolling began.
        scrolls = 0 # Initializes a counter.
        
        try: # Try block to safely attempt muting the video so it doesn't blast audio if running locally.
            mute_btn = driver.find_element(By.XPATH, "//button[@aria-label='Toggle audio']") # Hunts for the mute toggle button.
            mute_btn.click() # Clicks it.
        except: pass # If the button isn't found, ignore and proceed.

        while time.time() - start_time < max_time_seconds: # Loops continuously until the requested duration expires.
            dyn_sleep(14, account=account) # Watches the current video for around 14 seconds (simulating interest).
            
            ActionChains(driver).send_keys(Keys.ARROW_DOWN).perform() # Simulates a physical user pressing the Down Arrow key to scroll to the next video.
            scrolls += 1 # Increments the counter.
            
            if scrolls % 3 == 0: # Every 3rd scroll...
                logger.debug(f"Watched {scrolls} reels. Blending in...", account=account) # Print a background debug log to show it's still alive.
                
        logger.success(f"Warmup complete. Watched ~{scrolls} reels.", account=account) # Log completion.
    except Exception as e: # Catch random browser crashes or network timeouts during the scroll phase.
        logger.warning(f"Warmup scroll interrupted (safe to ignore): {e}", account=account) # Log a warning, but don't crash the bot since this is just an optional warmup phase.

def get_driver(profile_path): # Defines the massive function responsible for initializing the heavily-patched, anti-detect Chrome browser.
    logger.section("INITIALIZING STEALTH BROWSER") # Print section header.
    
    os.environ["DBUS_SESSION_BUS_ADDRESS"] = "/dev/null" # Mutes annoying dbus warnings in the Linux terminal.
    
    # --- FIX FOR "cannot create temp dir for unpacking extensions" ---
    os.environ["TMPDIR"] = tempfile.gettempdir() # Explicitly tells Chrome where the OS temp directory is, fixing a common crash on strict Android/Termux environments.
    
    # A list of highly realistic, recent Desktop User-Agent strings.
    DESKTOP_USER_AGENTS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15",
    ]
    user_agent = random.choice(DESKTOP_USER_AGENTS) # Randomly selects one User-Agent from the list.
    logger.info(f"User-Agent: {user_agent[:60]}...") # Logs a truncated version of it.
    
    nh_browser = shutil.which('chromium') or shutil.which('chromium-browser') # Asks the OS to find the path to the installed Chromium browser binary.
    nh_driver = shutil.which('chromedriver') # Asks the OS to find the path to the installed Chromedriver binary.

    options = Options() # Instantiates the Selenium Chrome Options object to configure startup arguments.

    options.add_argument('--no-sandbox') # Disables the Chrome sandbox. Required when running as root or inside Termux/Docker containers.
    options.add_argument('--disable-setuid-sandbox') # Further sandbox disabling.
    options.add_argument('--disable-seccomp-filter-sandbox') # Further sandbox disabling.
    options.add_argument('--disable-dev-shm-usage') # Fixes crashes on systems with low /dev/shm shared memory sizes (like Android).
    options.add_argument('--disable-gpu') # Disables hardware GPU acceleration, relying strictly on software rendering.
    options.add_argument('--disable-software-rasterizer') # Disables software rasterizing to save CPU cycles.
    options.add_argument('--disable-features=VizDisplayCompositor') # Disables advanced compositing to save CPU and RAM.
    options.add_argument('--ozone-platform=x11') # Explicitly tells Chromium to use the X11 display backend (matching our Xvfb server).
    options.add_argument('--no-zygote') # Disables the Zygote process fork architecture, saving RAM on embedded Linux systems.
    options.add_argument('--ignore-certificate-errors') # Ignores SSL/TLS certificate errors, useful if running behind certain proxies.
    
    # --- FIX FOR "cannot create temp dir for unpacking extensions" ---
    options.add_argument('--disable-extensions') # Disables Chrome extension loading entirely, saving massive RAM and fixing temp dir unpacking crashes.
    
    options.add_argument('--renderer-process-limit=1') # Strictly limits Chrome to spawning only 1 renderer process per tab, saving massive RAM.
    options.add_argument('--js-flags="--max-old-space-size=512"') # Limits the V8 Javascript engine to exactly 512MB of RAM, preventing Out-Of-Memory crashes.
    options.add_argument('--disable-accelerated-video-decode') # Disables hardware video decoding, pushing the load to software to ensure stability in Xvfb.
    options.add_argument('--disable-features=HardwareMediaKeyStack,MediaEngagementBypass') # Disables OS media keys and engagement bypass tracking.
    options.add_argument('--disable-background-timer-throttling') # Prevents Chrome from freezing background scripts (we need them active).
    options.add_argument('--disable-backgrounding-occluded-windows') # Prevents Chrome from freezing windows that are technically 'off screen' in Xvfb.
    options.add_argument('--disable-ipc-flooding-protection') # Disables IPC limits, preventing crashes under heavy Selenium load.
    options.add_argument('--disable-breakpad') # Disables Chrome's internal crash reporting tools (saves network/CPU).
    options.add_argument('--disk-cache-size=10485760') # Restricts Chrome's disk cache to roughly 10MB to prevent storage bloat.
    
    if not os.environ.get('DISPLAY'): # Checks if the OS doesn't have a DISPLAY variable set at all.
        logger.info("No virtual display detected. Running in standard headless mode.") # Log standard mode.
        options.add_argument('--headless=new') # Uses Chrome's new native headless mode.
    else: # If a DISPLAY variable IS set (our Xvfb server)...
        logger.info("Virtual Display (xvfb) detected. Running in GUI mode for maximum stealth!") # Log that we are running in true GUI mode (which bypasses almost all bot detectors).

    options.add_argument('--disable-blink-features=AutomationControlled') # A critical flag that tells Chrome to hide the 'navigator.webdriver = true' variable from websites.
    options.add_experimental_option("excludeSwitches", ["enable-automation"]) # Hides the "Chrome is being controlled by automated test software" banner.
    options.add_experimental_option('useAutomationExtension', False) # Disables internal automation extension.
    
    options.add_argument('--disable-infobars') # Disables UI info bars.
    options.add_argument('--disable-popup-blocking') # Allows popups (sometimes needed for login flows).
    options.add_argument('--disable-notifications') # Silences website notification requests.
    options.add_argument('--no-first-run') # Skips the "Welcome to Chrome" first-run wizard.
    options.add_argument('--password-store=basic') # Uses a basic unencrypted password store, avoiding OS keychain popups on Linux.
    options.add_argument(f'--user-agent={user_agent}') # Injects our spoofed, highly realistic User-Agent string.
    options.add_argument('--window-size=1920,1080') # Forces the viewport to standard 1080p Desktop resolution.
    options.add_argument('--start-maximized') # Starts the window maximized.
    options.add_argument('--mute-audio') # Mutes the entire browser instance at the OS level.
    
    os.makedirs(profile_path, exist_ok=True) # Ensures the profile directory physically exists.
    options.add_argument(f'--user-data-dir={profile_path}') # Tells Chrome to save and load all cookies, cache, and history from this persistent directory.
    options.set_capability('goog:loggingPrefs', {'performance': 'ALL'}) # Enables advanced Chrome Performance Logging, which we use later to intercept raw .mp4 network requests.

    with DRIVER_LOCK: # Acquires the Python threading lock to ensure two bots don't try to instantiate the Chromedriver binary at the exact same millisecond.
        logger.info("Acquired DRIVER_LOCK, launching Native ARM Chrome with Patched Binary...") # Log lock acquisition.
        driver = None # Initializes variable.
        log_path = os.path.join(profile_path, "chromedriver.log") # Defines path for driver logs.
        
        for attempt in range(1, 4):  # Loop allowing up to 3 attempts to boot the browser.
            try: # Try block.
                if not nh_driver or not nh_browser: # Sanity check.
                    raise Exception("System chromium/chromedriver not found.") # Throw error if missing.

                service = Service(executable_path=nh_driver, service_args=["--verbose", f"--log-path={log_path}"]) # Configures the Chromedriver service, forcing it to log verbose errors to the file.
                options.binary_location = nh_browser # Tells Selenium exactly where the Chromium executable lives.

                driver = webdriver.Chrome(service=service, options=options) # Finally instantiates the browser process.
                logger.success(f"Native ChromeDriver successfully initialized (attempt {attempt})!") # Log success.
                break # Break out of the retry loop.
            except Exception as e: # Catch boot failures.
                logger.error(f"Attempt {attempt} failed: {e}") # Log the failure reason.
                        
                if attempt < 3: # If we haven't hit the limit yet...
                    logger.warning(f"Retrying Chrome init in 10s...") # Warn.
                    time.sleep(10) # Sleep 10s to let OS clear zombie sockets.
                else: # If we failed 3 times...
                    logger.error("All Chrome launch attempts failed.") # Log critical failure.
                    raise e # Throw the error up the chain to crash the worker thread cleanly.
                    
        time.sleep(5) # Sleep 5 seconds after boot to let Chrome settle and build its internal caches.
    
    # A massive block of custom Javascript designed to overwrite variables in the DOM that bot-detection scripts (like Datadome or Akamai) look for.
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
    
    try: # Try block to inject the stealth JS via the Chrome DevTools Protocol (CDP). This ensures the script runs BEFORE any website HTML loads.
        driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {'source': stealth_js}) # Sends the CDP command.
        logger.success("Stealth JS injected!") # Log success.
    except Exception as e: # Catch CDP errors.
        logger.warning(f"CDP stealth injection failed: {e}") # Log warning.
        try: # Fallback: attempt to execute the JS normally in the current context.
            driver.execute_script(stealth_js)
        except:
            pass # Ignore.
    
    driver.set_window_size(1920, 1080) # Force window size one last time via Selenium command to ensure Xvfb respected it.
    logger.info(f"Profile: {profile_path}") # Log the profile location.
    logger.success("Browser ready with MAXIMUM anti-detection!") # Final success log.
    
    return driver # Return the fully booted and armored webdriver object.

def selenium_login(driver, username, password): # Defines the function to handle Instagram's login flow.
    driver.get("https://www.instagram.com/") # Navigates directly to the Instagram homepage.
    account_name = getattr(driver, 'account_name', None) # Safely extracts the account name attached to the driver object for logging.
    dyn_sleep(5, account=account_name) # Sleeps dynamically to let the massive React.js bundle load.
    
    login_s = SELECTORS.get('login', {}) # Fetches the list of login-related XPaths from the loaded selectors.json.
    
    try: # Try block to see if we are already logged in via cached cookies.
        wait_for_element(driver, login_s.get('inbox_link', ["//a[@href='/direct/inbox/']"]), timeout=5) # Looks for the Direct Message inbox icon, which only exists if logged in.
        logger.info("Already logged in.") # Log success.
        return # Exit the function early since no action is needed.
    except TimeoutException: # Catch the timeout if the inbox icon isn't found (meaning we are logged out).
        pass # Proceed to the login flow.

    logger.info("Logging in...") # Log intent.
    try: # Try block for the login sequence.
        logger.debug("Waiting 5s for page load...") # Debug log.
        dyn_sleep(5, account=account_name) # Sleep.

        # Waits up to 10 seconds for the username input field to appear.
        username_input = wait_for_element(driver, login_s.get('username', ["//input[@name='username']"]), timeout=10)
        # Waits up to 5 seconds for the password input field to appear.
        password_input = wait_for_element(driver, login_s.get('password', ["//input[@name='password']"]), timeout=5)
        
        human_type(username_input, username, account=account_name) # Uses the human_type helper to slowly type the username.
        dyn_sleep(1, account=account_name) # Pause.
        human_type(password_input, password, account=account_name) # Slowly types the password.
        
        # Waits for the submit button to become fully clickable.
        login_btn = wait_for_element(driver, login_s.get('submit_btn', ["//button[@type='submit']"]), timeout=5, clickable=True)
        dyn_sleep(1, account=account_name) # Final pause.
        check_interaction_pause(account_name) # Check if human intervened.
        login_btn.click() # Clicks the login button.
        logger.debug("Clicked login button.") # Debug log.
        
        dyn_sleep(8, account=account_name) # Sleep a massive 8 seconds to wait for the login API request and page redirect.
        
        try: # Try block to catch the "Save Your Login Info?" popup.
            save_info_btn = wait_for_element(driver, login_s.get('save_info_not_now', ["//button[text()='Not now']"]), timeout=5, clickable=True) # Looks for the 'Not now' button.
            save_info_btn.click() # Clicks it.
            dyn_sleep(2, account=account_name) # Sleep.
        except Exception: # Catch if popup doesn't appear.
            pass # Ignore.
            
        try: # Try block to catch the "Turn on Notifications?" popup.
            not_now_btn = wait_for_element(driver, login_s.get('notifications_not_now', ["//button[text()='Not Now']"]), timeout=5, clickable=True) # Looks for the button.
            not_now_btn.click() # Clicks it.
        except Exception: # Catch if popup doesn't appear.
            pass # Ignore.

        logger.success("Login sequence complete.") # Log success.

    except Exception as e: # Catch any major failure (e.g., page didn't load, IP blocked).
        logger.error(f"Login failed: {e}") # Log error.
        raise e # Throw error up to trigger worker retry loop.

def save_cookies_netscape(driver, filepath): # Defines a helper function to extract Selenium cookies and format them into a Netscape text file.
    with open(filepath, 'w') as f: # Opens the target file in write mode.
        f.write("# Netscape HTTP Cookie File\n") # Writes the mandatory Netscape header.
        for cookie in driver.get_cookies(): # Loops through every active cookie tracked by Selenium.
            domain = cookie.get('domain', '') # Extracts the domain.
            flag = 'TRUE' if domain.startswith('.') else 'FALSE' # Determines the sub-domain flag.
            path = cookie.get('path', '/') # Extracts the path.
            secure = 'TRUE' if cookie.get('secure') else 'FALSE' # Extracts the secure flag.
            expiration = str(int(cookie.get('expiry', time.time() + 3600))) # Extracts expiration, defaulting to 1 hour in the future.
            name = cookie.get('name', '') # Extracts cookie name.
            value = cookie.get('value', '') # Extracts cookie value.
            f.write(f"{domain}\t{flag}\t{path}\t{secure}\t{expiration}\t{name}\t{value}\n") # Writes the tab-separated string required by tools like yt-dlp.

def download_with_ytdlp(driver, url, output_folder, cookie_file): # Defines a function to try downloading videos via the yt-dlp CLI tool.
    logger.info(f"Attempting download with yt-dlp: {url}") # Log intent.
    try: # Try block.
        save_cookies_netscape(driver, cookie_file) # Immediately dump fresh Instagram cookies to disk so yt-dlp can bypass private/login-walled content.
        
        ydl_opts = { # Defines the configuration dictionary for the yt-dlp Python library.
            'outtmpl': os.path.join(output_folder, '%(id)s.%(ext)s'), # Tells it exactly where to save and how to name the file (video_id.extension).
            'format': 'bestvideo+bestaudio/best',  # Asks for the absolute highest quality video and audio streams, and to merge them.
            'merge_output_format': 'mp4', # Forces the final output container to be .mp4.
            'cookiefile': cookie_file, # Feeds it the Netscape cookie file we just generated.
            'quiet': True, # Suppresses normal console output.
            'no_warnings': True, # Suppresses warning outputs.
            'ffmpeg_location': FFMPEG_BIN # Explicitly points it to our verified FFmpeg binary path.
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl: # Instantiates the yt-dlp object.
            info = ydl.extract_info(url, download=True) # Instructs it to fetch the video info and commence downloading.
            filename = ydl.prepare_filename(info) # Asks yt-dlp what it named the file on disk.
            base, _ = os.path.splitext(filename) # Splits the filename to get just the base name without extension.
            final_filename = base + ".mp4" # Re-appends .mp4 to match our forced merge format.
            
            if os.path.exists(final_filename): # Checks if the resulting file exists.
                 logger.success(f"yt-dlp success: {final_filename}") # Log success.
                 return final_filename # Return the path.
            elif os.path.exists(filename): # Fallback check just in case it didn't merge to mp4.
                 return filename # Return the raw path.
            
    except Exception as e: # Catch yt-dlp download errors (e.g., Geo-blocks, DMCA, rate limits).
        logger.warning(f"yt-dlp failed: {e}") # Log warning.
    finally: # Always execute block.
        if os.path.exists(cookie_file): # Checks if cookie file is still there.
            try: # Try block.
                os.remove(cookie_file) # Delete it for security.
            except: # Catch errors.
                pass # Ignore.
    return None # Return None if download failed entirely.

def selenium_download_video(driver, reel_link, output_folder, cookie_file, grid_thumbnail_url=None): # Defines the master download coordinator function.
    account_name = getattr(driver, 'account_name', None) # Grabs account name.
    logger.info(f"Attempting to download {reel_link}") # Log intent.
    
    driver.get_log('performance') # Fetches and clears the Chrome performance log queue, establishing a clean slate.
    driver.get(reel_link) # Tells the browser to navigate directly to the specific Reel's URL.
    dyn_sleep(8, account=account_name) # Sleep dynamically to let the video completely buffer.
    
    video_url = None # Initialize variable for raw CDN URL.
    
    if grid_thumbnail_url: # Checks if the scraper passed a thumbnail URL found earlier on the profile grid.
        thumbnail_url = grid_thumbnail_url # Use it.
    else: # If no thumbnail was passed...
        thumbnail_url = None # Initialize to None.
        try: # Try block.
            thumbnail_url = driver.find_element(By.XPATH, "//meta[@property='og:image']").get_attribute("content") # Tries to scrape the OpenGraph metadata image URL from the raw HTML head.
        except: # Catch errors.
            pass # Ignore.

    # Primary Download Strategy: Use yt-dlp (Fastest, highest quality).
    ytdlp_path = download_with_ytdlp(driver, reel_link, output_folder, cookie_file)
    if ytdlp_path: # If yt-dlp succeeded...
        if thumbnail_url: # If we have a thumbnail URL...
             try: # Try block.
                base, _ = os.path.splitext(ytdlp_path) # Get base name.
                thumb_path = base + "_thumb.jpg" # Construct path for thumbnail image.
                if not os.path.exists(thumb_path): # If thumbnail doesn't exist yet...
                    with open(thumb_path, 'wb') as f: # Open file in write-binary mode.
                        f.write(requests.get(thumbnail_url).content) # Download the image via requests and write the raw bytes to disk.
             except Exception: # Catch errors.
                 pass # Ignore.
                 
        return process_video_ffmpeg(ytdlp_path) # Pass the downloaded file straight to FFmpeg for filtering and return the result.

    # Secondary Download Strategy: Network Interception (Fallback if yt-dlp gets blocked).
    try: # Try block.
        logs = driver.get_log('performance') # Asks Selenium to dump every single network request Chrome made while loading the page.
        for entry in logs: # Loop through every raw JSON log entry.
            try: # Try block.
                message = json.loads(entry['message'])['message'] # Parses the string into a dictionary and dives into the nested 'message' object.
                if message['method'] == 'Network.responseReceived': # Checks if this specific log is a network response.
                    response = message['params']['response'] # Extracts the response payload.
                    mime_type = response.get('mimeType', '') # Extracts the MIME type (e.g., 'text/html' or 'video/mp4').
                    url = response.get('url', '') # Extracts the actual URL of the resource.
                    
                    if 'video' in mime_type or 'mp4' in mime_type: # Checks if the MIME type indicates a video file.
                        if 'cdninstagram.com' in url: # Checks if the URL originates from Instagram's official Content Delivery Network.
                            url = re.sub(r'[&?]bytestart=\d+', '', url) # Uses Regex to strip bandwidth-limiting query parameters, forcing the CDN to deliver the whole file.
                            url = re.sub(r'[&?]byteend=\d+', '', url) # Strip more bandwidth parameters.
                            video_url = url # Save the raw, direct, full-file CDN URL.
                            break # Break the loop, we found what we need.
            except: # Catch parsing errors for weirdly formatted logs.
                continue # Skip and check next log.
    except Exception: # Catch general failure to retrieve performance logs.
        pass # Ignore.

    # Tertiary Strategy: Pre-flight Request Interception (If response received failed).
    if not video_url: # If we still don't have a URL...
         try: # Try block.
            for entry in logs: # Re-loop through logs.
                try: # Try block.
                    message = json.loads(entry['message'])['message'] # Parse.
                    if message['method'] == 'Network.requestWillBeSent': # Check if this log is a request *about* to be sent.
                        url = message['params']['request']['url'] # Extract URL.
                        if '.mp4?' in url or url.endswith('.mp4'): # Brute-force check if the URL string has '.mp4' in it.
                             video_url = url # Save URL.
                             break # Break loop.
                except: # Catch errors.
                    continue # Skip.
         except: # Catch general errors.
             pass # Ignore.

    if not video_url: # If ALL strategies failed to find a valid CDN link...
        return None # Give up and return None.

    # Execution of Fallback Download
    try: # Try block to manually download the file using the Python requests library.
        filename = reel_link.rstrip('/').split('/')[-1] + ".mp4" # Constructs filename using the unique Reel ID.
        filepath = os.path.join(output_folder, filename) # Full path.
        
        s = requests.Session() # Initializes a requests session to maintain cookies/headers across requests.
        s.headers.update({ # Injects spoofed headers to bypass CDN blocking.
            "User-Agent": driver.execute_script("return navigator.userAgent;"), # Steals the exact User-Agent the Chrome browser is currently using via Javascript.
            "Referer": "https://www.instagram.com/" # Spoofs the referer to make it look like the request came from clicking a link inside the app.
        })
        for cookie in driver.get_cookies(): # Loops through Selenium's cookies.
            s.cookies.set(cookie['name'], cookie['value']) # Injects them directly into the requests session.
            
        r = s.get(video_url, stream=True) # Makes a streaming GET request to the raw CDN URL.
        r.raise_for_status() # Throws an error immediately if the server returns a 403 Forbidden or 404 Not Found.

        with open(filepath, 'wb') as f: # Opens the destination file in write-binary mode.
            for chunk in r.iter_content(chunk_size=8192): # Streams the download in 8KB chunks so we don't blow up system RAM with a massive video file.
                f.write(chunk) # Writes chunk to disk.
                
        if thumbnail_url: # If we have a thumbnail URL...
            try: # Try block.
                thumb_filename = reel_link.rstrip('/').split('/')[-1] + "_thumb.jpg" # Construct name.
                thumbnail_path = os.path.join(output_folder, thumb_filename) # Construct path.
                
                thumb_r = s.get(thumbnail_url, stream=True) # Request the thumbnail.
                thumb_r.raise_for_status() # Check status.
                
                with open(thumbnail_path, 'wb') as f: # Open file.
                    for chunk in thumb_r.iter_content(chunk_size=8192): # Stream chunks.
                        f.write(chunk) # Write to disk.
            except Exception: # Catch errors.
                pass # Ignore.
        
        return process_video_ffmpeg(filepath) # Send the manually downloaded file to FFmpeg for filtering and return the result.
    except Exception: # Catch total failure of manual download.
        return None # Return None.

def selenium_upload_reel(driver, video_path, caption, thumbnail_path=None): # Defines the massive, brittle function that handles simulating a human uploading a video via the Desktop UI.
    account_name = getattr(driver, 'account_name', None) # Get account name.
    logger.info("Starting upload process...") # Log intent.
    
    up_s = SELECTORS.get('upload', {}) # Load the dictionary of UI XPaths from selectors.json.
    
    try: # Giant try block to catch any UI changes or popups that break the flow.
        check_interaction_pause(account_name) # Ensure a human isn't currently using the mouse.
        try: # Try block to find the "Create" button on the sidebar.
            create_btn = wait_for_element(driver, up_s.get('create_btn', ["//*[@aria-label='New post']"]), timeout=10, clickable=True) # Looks for the button.
            try: # Nested try block to click it.
                create_btn.click() # Standard Selenium click.
            except Exception: # If the click is intercepted by another element...
                create_btn.find_element(By.XPATH, "./ancestor::a | ./ancestor::div[@role='button']").click() # Navigate up the DOM tree and try clicking the parent wrapper instead.
        except TimeoutException: # If the primary selectors timeout...
            create_btn = driver.find_element(By.XPATH, "//span[contains(text(), 'Create')]") # Final hardcoded brute-force text search.
            create_btn.click() # Click it.
            
        dyn_sleep(3, account=account_name) # Sleep while modal loads.
        
        try: # Try block for the secondary "Post" menu option (Instagram sometimes hides Create inside a sub-menu).
            post_option = wait_for_element(driver, up_s.get('post_option', ["//span[text()='Post']"]), timeout=5, clickable=True) # Look for it.
            post_option.click() # Click it.
            dyn_sleep(3, account=account_name) # Sleep.
        except Exception: # If the sub-menu didn't exist...
            pass # Ignore.

        check_interaction_pause(account_name) # Check human interaction.
        try: # Try block to find the hidden HTML file input tag.
            file_input = wait_for_element(driver, up_s.get('file_input', ["//input[@type='file']"]), timeout=10) # Look for the input tag.
        except TimeoutException: # If the input tag is totally missing from the DOM...
            sel_select_btn = wait_for_element(driver, up_s.get('select_from_computer', ["//button[contains(text(), 'Select from computer')]"]), timeout=5, clickable=True) # Fallback: look for the visible button.
            sel_select_btn.click() # Click it (this forces React to inject the input tag into the DOM).
            dyn_sleep(1, account=account_name) # Wait 1s for DOM update.
            file_input = driver.find_element(By.XPATH, "//input[@type='file']") # Find the newly injected tag.
            
        file_input.send_keys(os.path.abspath(video_path)) # Bypasses the OS file-picker dialogue entirely by sending the absolute path string directly into the HTML file input tag.
        dyn_sleep(5, account=account_name)  # Sleeps 5 seconds to let Instagram process the local file and render the video player preview.

        try: # Try block for generic "OK" confirmation popups that sometimes appear after video load.
             ok_btn = wait_for_element(driver, up_s.get('ok_btn', ["//button[text()='OK']"]), timeout=5, clickable=True) # Look for OK.
             ok_btn.click() # Click it.
             dyn_sleep(2, account=account_name) # Sleep.
        except Exception: # If no popup...
             pass # Ignore.
        
        check_interaction_pause(account_name) # Check human interaction.
        
        # --- RESILIENT CROP STEP ---
        # This section is notoriously fragile because Instagram constantly A/B tests the crop menu.
        try: # Try block for crop adjustments.
            dyn_sleep(4, account=account_name) # Sleep.
            
            crop_btn_selectors = up_s.get('crop_btn', [ # Define a long list of increasingly desperate XPaths to find the crop icon.
                "//button[@type='button'][.//svg[@aria-label='Select crop']]",
                "//button[contains(@class, '_aswp')][.//svg[@aria-label='Select crop']]",
                "/html/body/div[4]/div[1]/div/div[3]/div/div/div/div/div/div/div/div[2]/div[1]/div/div/div/div/div[1]/div/div[2]/div" # Absolute last resort.
            ])
            
            crop_btn = None # Initialize variable.
            for sel in crop_btn_selectors: # Loop selectors.
                try: # Try block.
                    crop_btn = WebDriverWait(driver, 3).until(EC.presence_of_element_located((By.XPATH, sel))) # Wait 3s for element.
                    if crop_btn:  # If found...
                        break # Break loop.
                except Exception: # Catch timeout.
                    continue # Try next selector.
                    
            if crop_btn: # If we successfully found the button...
                try: # Try block.
                    ActionChains(driver).move_to_element(crop_btn).pause(0.5).click().perform() # Try clicking it using simulated mouse movement.
                except Exception: # Catch interception.
                    driver.execute_script("arguments[0].click();", crop_btn) # Fallback: Execute raw Javascript directly on the element to force a click, bypassing any transparent overlays blocking it.
                
                dyn_sleep(2, account=account_name) # Sleep for dropdown animation.
                
                orig_selectors = up_s.get('crop_original', [ # List of selectors for the "Original Aspect Ratio" menu option.
                    "//span[contains(text(), 'Original')]/ancestor::div[@role='button']",
                    "//span[text()='Original']",
                    "/html/body/div[4]/div[1]/div/div[3]/div/div/div/div/div/div/div/div[2]/div[1]/div/div/div/div/div[1]/div/div[1]/div/div[1]"
                ])
                
                orig_opt = None # Initialize.
                for sel in orig_selectors: # Loop.
                    try: # Try block.
                        orig_opt = WebDriverWait(driver, 3).until(EC.presence_of_element_located((By.XPATH, sel))) # Search.
                        if orig_opt:  # If found.
                            break # Break.
                    except Exception: # Catch.
                        continue # Next.
                        
                if orig_opt: # If we found the option...
                    try: # Try.
                        ActionChains(driver).move_to_element(orig_opt).pause(0.5).click().perform() # Mouse click.
                    except Exception: # Catch.
                        driver.execute_script("arguments[0].click();", orig_opt) # JS force click.
                    dyn_sleep(2, account=account_name) # Sleep.
                else: # If option not found...
                    logger.warning("Could not find 'Original' crop option. Proceeding with default.", account=account_name) # Log warning.
            else: # If crop button not found...
                logger.warning("Could not find Crop button. Proceeding with default aspect ratio.", account=account_name) # Log warning.

        except Exception as e: # Catch any major crash in the crop flow.
             logger.warning(f"Crop adjustment skipped (Instagram UI change?). Proceeding safely.", account=account_name) # Log and proceed safely.

        check_interaction_pause(account_name) # Check human.
        next_btn_1 = wait_for_element(driver, up_s.get('next_btn', ["//div[text()='Next']"]), timeout=20, clickable=True) # Look for the first Next button (Filter select screen).
        next_btn_1.click() # Click it.
        dyn_sleep(3, account=account_name) # Sleep.
        
        next_btn_2 = wait_for_element(driver, up_s.get('next_btn', ["//div[text()='Next']"]), timeout=10, clickable=True) # Look for the second Next button (Trim select screen).
        next_btn_2.click() # Click it.
        dyn_sleep(3, account=account_name) # Sleep.
        
        check_interaction_pause(account_name) # Check human.
        
        # --- CAPTION INJECTION ---
        caption_selectors = up_s.get('caption_area', [ # Array of brutal selectors to find the complex React DraftJS text editor.
            "//div[@data-lexical-editor='true']",
            "//div[@role='textbox' and contains(@aria-label, 'Write a caption')]",
            "//div[contains(@class, 'notranslate') and @role='textbox']",
            "//div[@role='textbox']",
            "//*[@aria-label='Write a caption...']",
            "//div[contains(@class, 'notranslate')]"
        ])
        
        caption_area = None # Initialize.
        for sel in caption_selectors: # Loop.
            try: # Try.
                caption_area = WebDriverWait(driver, 8).until(EC.element_to_be_clickable((By.XPATH, sel))) # Search.
                break # Break.
            except Exception: # Catch.
                continue # Next.
        
        if not caption_area: # If the text box is totally missing...
            raise Exception("CRITICAL: Could not find caption textarea with any selector!") # Throw a critical error to pause the bot.
        
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", caption_area) # Uses JS to force the browser window to scroll until the text box is perfectly centered on screen.
        time.sleep(0.5) # Wait for smooth scroll animation to finish.
        caption_area.click() # Click into the box to focus it.
        dyn_sleep(1, account=account_name) # Wait.
        
        caption_injected = False # Boolean flag to track if we successfully wrote the text.
        
        def is_box_filled(el): # Defines a quick helper function to test if the text box actually contains our caption.
            try: # Try block.
                val = (el.text or el.get_attribute('textContent') or el.get_attribute('innerText') or "").strip() # Extracts text using 3 different JS properties to cover all bases.
                if val == "Write a caption..." or not val: # If it's the default placeholder or empty...
                    return False # Return False.
                return len(val) > 10 # Return True if there's more than 10 characters of text in it.
            except Exception: # Catch errors.
                return False # Return False.

        try: # Primary Injection Strategy: Raw DOM Event Spoofing. This is instant and bypasses anti-bot typing detection.
            driver.execute_script("""
                var el = arguments[0];
                var txt = arguments[1];
                el.focus();
                el.innerText = txt;
                el.dispatchEvent(new InputEvent('input', { bubbles: true, cancelable: true, data: txt }));
                el.dispatchEvent(new Event('change', { bubbles: true }));
                el.dispatchEvent(new KeyboardEvent('keydown', { bubbles: true, cancelable: true, key: ' ', code: 'Space' }));
                el.dispatchEvent(new KeyboardEvent('keyup', { bubbles: true, cancelable: true, key: ' ', code: 'Space' }));
            """, caption_area, caption) # Injects the text and fires 4 separate JS events to trick React into realizing the text was pasted.
            dyn_sleep(2, account=account_name) # Sleep to let React re-render.
            if is_box_filled(caption_area): # Check if the text actually stuck.
                caption_injected = True # Mark success.
        except Exception: # Catch JS execution errors.
            pass # Ignore.
        
        if not caption_injected: # Secondary Strategy: Slow simulated human typing chunk by chunk (Fallback).
            try: # Try block.
                caption_area.click() # Re-focus box.
                time.sleep(0.5) # Wait.
                chunk_size = 30 # Define chunk size to type 30 chars at a time.
                for i in range(0, len(caption), chunk_size): # Loop over the string in 30-char chunks.
                    chunk = caption[i:i + chunk_size] # Slice chunk.
                    try: # Try block.
                        caption_area.send_keys(chunk) # Send chunk via Selenium.
                        time.sleep(random.uniform(0.1, 0.3)) # Wait randomly.
                    except Exception: # Catch sendkeys errors.
                        pass # Ignore.
                
                if is_box_filled(caption_area): # Check if text stuck.
                    caption_injected = True # Mark success.
            except Exception: # Catch loop errors.
                pass # Ignore.
        
        dyn_sleep(3, account=account_name) # Sleep for final validation.
        
        check_interaction_pause(account_name) # Check human.
        share_btn = wait_for_element(driver, up_s.get('share_btn', ["//div[text()='Share']"]), timeout=15, clickable=True) # Look for final Share button.
        share_btn.click() # Click it to upload.
        
        # Wait up to 300 seconds (5 minutes) for the "Your reel has been shared" popup to appear. This takes a long time on slow Android connections.
        wait_for_element(driver, up_s.get('confirm', ["//span[contains(text(), 'shared')] | //img[contains(@alt, 'Animated checkmark')]"]), timeout=300)
        logger.success("Upload confirmed!") # Log massive success.
        
        try: # Try block to close the success modal.
            close_btn = wait_for_element(driver, up_s.get('close_btn', ["//*[@aria-label='Close']"]), timeout=10, clickable=True) # Look for X button.
            close_btn.click() # Click it.
        except Exception: # Catch failure.
            driver.get("https://www.instagram.com/") # Forcefully navigate back home as a fallback.

    except Exception as e: # Catch any major failure anywhere in the entire upload flow.
        driver.save_screenshot(os.path.join(os.getcwd(), "upload_error.png")) # Save a screenshot of exactly what the browser was looking at when it crashed for debugging.
        raise e # Throw the error to trigger the Error Pause mechanism.

def load_ledger(ledger_file): # Defines a function to load the local database of processed video IDs.
    try: # Try block.
        with open(ledger_file, "r") as f: # Open the JSON file in read mode.
            return set(json.load(f)) # Parse the array into a Python Set (O(1) lookup time) and return it.
    except: # Catch missing file or corrupted JSON.
        return set() # Return an empty set to start fresh.

def save_ledger(ledger, ledger_file): # Defines a function to save the memory database back to the hard drive.
    with open(ledger_file, "w") as f: # Open the JSON file in write mode.
        json.dump(list(ledger), f, indent=4) # Convert the Set back to a List and write it with pretty indentation.

def load_checkpoint(checkpoint_file): # Defines a function to load the last exact video ID processed in case of a crash.
    try: # Try block.
        with open(checkpoint_file, "r") as f: # Open the checkpoint JSON.
            return json.load(f).get("last_processed_reel_id") # Extract and return the specific string value.
    except: # Catch errors.
        return None # Return None.

def save_checkpoint(reel_id, checkpoint_file): # Defines a function to overwrite the checkpoint file with the newest ID.
    with open(checkpoint_file, "w") as f: # Open in write mode.
        json.dump({"last_processed_reel_id": str(reel_id)}, f) # Write a tiny JSON dictionary containing the ID string.

def get_reels_from_profile(driver, username, max_count=10): # Defines a function to scrape URLs and thumbnails from a target user's profile grid.
    account_name = getattr(driver, 'account_name', None) # Get current bot account name.
    print(f"Scraping reels from {username}...") # Print console intent.
    driver.get(f"https://www.instagram.com/{username}/reels/") # Force navigation directly to the target's Reels tab.
    dyn_sleep(5, account=account_name) # Sleep to let the grid load.
    
    reels_data = {} # Initialize an empty dictionary to hold mapping of {URL: Thumbnail_URL}.
    scroll_attempts = 0 # Initialize counter.
    max_scrolls = 5 # Set hard limit on scrolling to prevent infinite loops on massive profiles.
    
    last_height = driver.execute_script("return document.body.scrollHeight") # Execute JS to measure the exact pixel height of the currently loaded webpage.
    
    scraping_s = SELECTORS.get('scraping', {}) # Load specific scraping XPaths.
    link_selectors = scraping_s.get('reel_link', ["//a[contains(@href, '/reel/')]"]) # Load XPaths looking for hyperlinks containing '/reel/'.
    thumb_selectors = scraping_s.get('thumbnail_img', [".//img"]) # Load XPaths looking for image tags.
    
    while len(reels_data) < max_count and scroll_attempts < max_scrolls: # Loop until we have enough videos OR we hit the scroll limit.
        links = find_elements(driver, link_selectors) # Call non-blocking helper to grab all links currently visible in the DOM.
        for link in links: # Loop through every found link element.
            try: # Try block.
                href = link.get_attribute("href") # Extract the raw URL string from the element's 'href' attribute.
                if href not in reels_data: # If we haven't already saved this link...
                    try: # Try block.
                        img_elements = find_elements(link, thumb_selectors) # Search INSIDE the link element for an image tag.
                        if img_elements: # If found...
                            thumbnail_url = img_elements[0].get_attribute("src") # Extract the raw image URL.
                            reels_data[href] = thumbnail_url # Map the reel URL to the thumbnail URL in our dictionary.
                        else: # If no image found...
                            reels_data[href] = None # Map the reel URL to None.
                    except Exception: # Catch errors.
                        reels_data[href] = None # Map to None.
            except Exception: # Catch element stale errors.
                continue # Skip.
        
        if len(reels_data) >= max_count: # If we've collected enough data...
            break # Break out of the scroll loop entirely.
            
        check_interaction_pause(account_name) # Check for human intervention.
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);") # Execute JS to forcefully scroll the browser window to the absolute bottom of the page, triggering React's infinite load API.
        dyn_sleep(3, account=account_name) # Sleep to let the new grid items render.
        new_height = driver.execute_script("return document.body.scrollHeight") # Measure the new pixel height of the page.
        
        if new_height == last_height: # If the height didn't change (meaning no new items loaded)...
            scroll_attempts += 1 # Increment the failure counter.
        last_height = new_height # Update tracker for next loop.
        
    logger.info(f"Found {len(reels_data)} reels.", account=username) # Log the final count.
    return list(reels_data.items())[:max_count] # Convert the dictionary into a List of Tuples, slice off any excess items, and return.

def run_account_worker(account_config): # Defines the massive master function that coordinates the entire lifecycle for a single bot.
    username = account_config.get("username") # Extract bot username.
    password = account_config.get("password") # Extract bot password.
    target_username = account_config.get("target_username") # Extract the profile it is supposed to steal from.
    max_reels = int(account_config.get("max_reels", 100)) # Extract maximum scrape limit.
    repost_interval = int(account_config.get("repost_interval", 2000)) # Extract the baseline sleep time between uploads.
    custom_prompt = account_config.get("custom_prompt") # Extract the custom AI prompt, if any.

    if not username or not password: # Guard clause: if credentials are missing...
        logger.error(f"Missing credentials for account config: {account_config}") # Log error.
        return # Terminate thread.

    paths = setup_account_env(username) # Generate all directory paths for this specific user.
    logger.info("Worker node initialized and ready.", account=username) # Log readiness.

    # --- PHASE 0: INITIAL LOGIN SYNC ---
    logger.section(f"PHASE 0: SECURING INITIAL LOGIN FOR @{username}") # Print section banner.
    with ChromeEngineLock(username): # Request the exclusive OS Queue Lock using our new fcntl implementation. Thread freezes here until lock is acquired.
        driver = None # Initialize driver variable.
        try: # Try block.
            driver = get_driver(paths['profile_path']) # Boot the anti-detect browser.
            driver.account_name = username # Attach username to object for logging context.
            selenium_login(driver, username, password) # Execute the login flow to ensure valid cookies.
            logger.success(f"Phase 0 Login Sync Complete.", account=username) # Log success.
        except Exception as e: # Catch crash.
            logger.error(f"Phase 0 Login failed: {e}", account=username) # Log error.
        finally: # Always execute block.
            if driver: # If browser is open...
                try:  # Try block.
                    driver.quit() # Command Selenium to gracefully close the browser and kill the chromedriver process.
                except:  # Catch errors.
                    pass # Ignore.
    
    dyn_sleep(5, account=username) # Sleep 5s after releasing the lock to let OS breathe.

    while True: # Master infinite loop. The bot runs forever until manually killed.
        logger.section(f"PHASE 1: SCRAPING REELS FOR @{username}") # Print phase banner.
        
        with ChromeEngineLock(username): # Request OS lock for scraping phase.
            driver = None # Init.
            try: # Try block.
                driver = get_driver(paths['profile_path']) # Boot browser.
                driver.account_name = username # Attach context.
                selenium_login(driver, username, password) # Validate login session.
                ledger = load_ledger(paths['ledger_file']) # Load database of completed videos.
                reels_data = get_reels_from_profile(driver, target_username, max_count=max_reels) # Execute scraping function.
                logger.success(f"Found {len(reels_data)} reels.", account=username) # Log count.
            except Exception as e: # Catch scraping crash.
                logger.error(f"Scraping failed: {e}", account=username) # Log error.
                pause_for_error_resolution(username) # Trigger the red UI error pause, freezing until human intervenes.
                if driver:  # After human resumes...
                    driver.quit() # Kill the browser.
                smart_sleep(300, username) # Sleep for 5 minutes before trying the loop again.
                continue # Skip to next loop iteration.
            finally: # Always execute block.
                if driver: # If browser open...
                    try:  # Try.
                        driver.quit() # Close browser to free RAM immediately before processing begins.
                    except:  # Catch.
                        pass # Ignore.
            
        logger.info("Browser closed to FREE RAM.", account=username) # Log RAM optimization.
        dyn_sleep(5, account=username) # Sleep.
        
        all_processed = True # Initialize boolean flag to check if we ran out of new content.
        for reel_url, grid_thumbnail_url in reels_data: # Loop through every video scraped from the profile grid.
            reel_id = reel_url.rstrip('/').split('/')[-1] # Extract the unique string ID from the end of the URL.
            ledger = load_ledger(paths['ledger_file']) # Reload the ledger (in case another thread updated it).
            
            if reel_id in ledger: # If this video ID is already in our completed database...
                continue # Skip it instantly.
                
            all_processed = False # Mark that we found at least one new piece of content.
            logger.section(f"PHASE 2: PROCESSING REEL {reel_id}") # Print phase banner.
            
            with ChromeEngineLock(username): # Request OS lock for the heavy lifting phase (Download/AI/Upload).
                upload_driver = None # Init.
                try: # Massive try block wrapping the entire core loop.
                    upload_driver = get_driver(paths['profile_path']) # Boot the browser.
                    upload_driver.account_name = username # Attach context.
                    selenium_login(upload_driver, username, password) # Validate login.
                    
                    warmup_time = random.randint(120, 240) # Randomize a warmup scroll time between 2 and 4 minutes.
                    human_warmup_scroll(upload_driver, max_time_seconds=warmup_time, account=username) # Execute algorithmic trust-building scroll.
                    
                    video_path = None # Initialize variable to hold the final processed .mp4 path.
                    for attempt in range(1, 3):  # Loop allowing up to 2 attempts to download the video.
                        logger.info(f"Download & Process Phase (Attempt {attempt}/2)...", account=username) # Log attempt.
                        # Execute the master download function, which handles fallback logic and FFmpeg encoding automatically.
                        video_path = selenium_download_video(upload_driver, reel_url, paths['reels_dir'], paths['cookies_file'], grid_thumbnail_url)
                        
                        if video_path: # If a valid path is returned...
                            break # Break out of the retry loop.
                        else: # If download failed...
                            logger.warning(f"Attempt {attempt} failed to produce a valid video. Retrying in 10s...", account=username) # Log warning.
                            dyn_sleep(10, account=username) # Sleep 10s before retry.
                            
                    if not video_path: # If both attempts failed completely...
                        logger.error(f"Reel {reel_id} critically failed 2 attempts. Marking as processed and skipping.", account=username) # Log error.
                        ledger.add(reel_id) # Add the broken ID to the database anyway so we don't get permanently stuck trying to download a dead link.
                        save_ledger(ledger, paths['ledger_file']) # Save database.
                        save_checkpoint(reel_id, paths['checkpoint_file']) # Save checkpoint.
                        continue  # Skip to the next video in the loop.
                        
                    # Execute the massive Gemini AI call to generate the psychological caption text.
                    caption = generate_caption(video_path, custom_prompt=custom_prompt, username=username)
                    
                    # Execute the brittle UI simulation to upload the video and paste the text.
                    selenium_upload_reel(upload_driver, video_path, caption)
                    
                    cooldown_time = random.randint(60, 120) # Randomize a cooldown scroll time between 1 and 2 minutes.
                    human_warmup_scroll(upload_driver, max_time_seconds=cooldown_time, account=username) # Execute scroll to prevent "post-and-run" detection flags.
                    
                    ledger.add(reel_id) # Add the successfully posted video to the database.
                    save_ledger(ledger, paths['ledger_file']) # Save database to disk.
                    save_checkpoint(reel_id, paths['checkpoint_file']) # Save checkpoint file.
                    
                    try: # Try block for local cleanup.
                        os.remove(video_path) # Delete the heavily encoded, uploaded video file to save hard drive space.
                        thumb_path = video_path.replace(".mp4", "_thumb.jpg")  # Construct the assumed thumbnail path.
                        if os.path.exists(thumb_path):  # If the thumbnail image downloaded...
                            os.remove(thumb_path) # Delete it.
                    except Exception: # Catch deletion errors.
                        pass # Ignore.

                except Exception as e: # Catch ANY crash during the entire download/AI/upload pipeline.
                    logger.error(f"Error processing {reel_id}: {e}", account=username) # Log the exact crash reason.
                    pause_for_error_resolution(username) # Trigger red UI error pause.
                finally: # Always execute block.
                    if upload_driver:  # If the browser is open...
                        try:  # Try block.
                            upload_driver.quit() # Close it and kill Chromedriver.
                        except:  # Catch block.
                            pass # Ignore.
            
            # After releasing the lock, calculate how long this specific bot should sleep before doing the next video.
            wait_check = max(60, random.uniform(repost_interval - 500, repost_interval + 500)) # Randomizes the interval by +/- 500 seconds, ensuring it never goes below 60 seconds.
            smart_sleep(wait_check, username) # Executes the smart sleep function, dropping into the RAM-saver background mode.
            
        if all_processed: # If the loop finished and we never flipped the flag (meaning every single video on the target's grid was already in our database)...
            logger.info("No new reels found. Sleeping for 60 minutes before re-scraping.", account=username) # Log that we are caught up.
            smart_sleep(3600, username) # Force a massive 1-hour sleep to prevent spamming Instagram's servers searching for non-existent content.

if __name__ == "__main__": # Standard Python boilerplate to check if this script was executed directly from the terminal (not imported).
    import argparse # Imports argparse to handle command-line arguments.
    
    parser = argparse.ArgumentParser(description="Automator PRO Worker") # Initializes argument parser.
    parser.add_argument('--account', type=str, help='Run a specific account from config') # Adds the --account flag requirement.
    args = parser.parse_args() # Parses the provided terminal arguments into an object.

    logger.banner() # Calls the logger to print the massive ASCII art banner.
    
    ACCOUNTS_FILE = os.path.join(SCRIPT_DIR, "config.json") # Defines the path to the configuration JSON.
    accounts = [] # Initializes empty list.
    
    if os.path.exists(ACCOUNTS_FILE): # If config exists...
        try: # Try block.
            with open(ACCOUNTS_FILE, "r") as f: # Open it.
                accounts = json.load(f) # Load array of dictionaries.
        except Exception: # Catch json parsing errors.
            pass # Ignore.
    
    if not accounts: # If the array is empty...
        exit(1) # Terminate the script immediately with an error code.
            
    if args.account: # If the script was launched by dashboard.py requesting a specific account...
        accounts = [acc for acc in accounts if acc.get("username") == args.account] # Filter the array down to just that specific account.
        if not accounts: # If that account wasn't found in the config...
            exit(1) # Terminate.
        run_account_worker(accounts[0]) # Launch the master worker loop sequentially in the main thread (since this is a dedicated subprocess).
    else: # If launched directly via CLI without arguments (Legacy mode)...
        workers = [] # Initialize list to track thread objects.

        logger.section("STARTING MULTI-ACCOUNT WORKERS") # Print section header.

        for i, account in enumerate(accounts): # Loop over every account in config.
            try: # Try block.
                t = threading.Thread( # Create a new thread object.
                    target=run_account_worker, # Point it to the master loop function.
                    args=(account,), # Pass the account config dictionary as an argument.
                    daemon=True # Make it a daemon thread so it dies automatically if the main script closes.
                )
                t.start() # Start the thread running in the background.
                workers.append(t) # Append object to list.

                logger.success( # Log success.
                    f"Worker thread started for @{account.get('username')}",
                    account=account.get("username")
                )

                # Stagger the initial boot to prevent massive CPU spike on startup
                if i < len(accounts) - 1: # If this isn't the final account in the list...
                    logger.info("Waiting 30s before initiating next worker...") # Log waiting period.
                    time.sleep(30) # Sleep 30s so 10 Chromes don't all boot at once and crash the device.

            except Exception as e: # Catch threading errors.
                logger.error( # Log error.
                    f"Failed to start worker for @{account.get('username')}: {e}"
                )

        logger.success(f"{len(workers)} worker(s) active.") # Log total active workers.

        try: # Try block wrapping the infinite keep-alive loop.
            while True: # Infinite loop.
                alive_workers = [w for w in workers if w.is_alive()] # Uses list comprehension to count exactly how many thread objects are still reporting 'alive'.

                if len(alive_workers) != len(workers): # If the alive count is less than the total count (meaning a thread crashed invisibly)...
                    logger.warning( # Log warning.
                        f"Some workers stopped unexpectedly. Alive: {len(alive_workers)}/{len(workers)}"
                    )

                uptime = datetime.datetime.now() - logger._stats["start_time"] # Calculate total time script has been running.

                logger.info( # Print periodic heartbeat log showing overall system health.
                    f"System running | Uptime: {str(uptime).split('.')[0]} | "
                    f"Workers Alive: {len(alive_workers)}"
                )

                time.sleep(300) # Sleep for 5 minutes between health checks.

        except KeyboardInterrupt: # Catches user pressing CTRL+C.
            logger.warning("Shutdown signal received. Exiting gracefully...") # Log intent.
            os._exit(0) # Terminate Python process forcibly and instantly.