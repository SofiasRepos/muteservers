from base64 import b64decode
from os import getlogin, listdir
from os import getenv, listdir
from json import loads
from re import findall
from urllib.request import Request, urlopen
from subprocess import Popen, PIPE
import requests, json, os
from datetime import datetime
import Modules.utils as utils

try:
    from win32crypt import CryptUnprotectData
except:
    os.system('pip install pywin32')
    os.system('pip install --upgrade pywin32')
try:
     from Crypto.Cipher import AES
except:
    os.system('pip install pycryptodome==3.14.1') 


def getip():
    ip = "None"
    try:
        ip = urlopen(Request("https://api.ipify.org")).read().decode().strip()
    except: pass
    return ip
def gethwid():
    p = Popen("wmic csproduct get uuid", shell=True, stdin=PIPE, stdout=PIPE, stderr=PIPE)
    return (p.stdout.read() + p.stderr.read()).decode().split("\n")[1]


def decrypt(buff, master_key):
    try:
        return AES.new(
            CryptUnprotectData(master_key, None, None, None, 0)[1], 
            AES.MODE_GCM, 
            buff[3:15]).decrypt(buff[15:])[:-16].decode()
    except:
        return "Error"

def getheaders(token):
    return {
        'Authorization': token
    }

def info(token):
    user_response = requests.get('https://discord.com/api/v9/users/@me', headers=getheaders(token))
    
    if user_response.status_code == 200:
        user_data = user_response.json()
        username = user_data['username']
        return username
    else:
        return None

def fetch_tokens(selected_path):
    tokens = set()  # Use a set to eliminate duplicates

    try:
        with open(selected_path + "\\Local State", "r") as file:
            local_state = loads(file.read())
            master_key = b64decode(local_state['os_crypt']['encrypted_key'])[5:]
    except Exception as e:
        print(f"Error reading Local State: {e}")
        return []

    leveldb_path = selected_path + "\\Local Storage\\leveldb\\"
    for file_name in listdir(leveldb_path):
        if not file_name.endswith(".ldb") and not file_name.endswith(".log"):
            continue
        try:
            with open(leveldb_path + file_name, "r", errors='ignore') as file:
                for line in file.readlines():
                    line = line.strip()
                    for token in findall(r"dQw4w9WgXcQ:[^.*\['(.*)'\].*$][^\"]*", line):
                        tokens.add(token)  # Add to set
        except Exception as e:
            print(f"Error reading leveldb files: {e}")
            continue

    decrypted_tokens = []
    for token in tokens:
        if token.endswith("\\"):
            token = token.replace("\\", "")
        try:
            decrypted_tokens.append(decrypt(b64decode(token.split('dQw4w9WgXcQ:')[1]), master_key))
        except Exception as e:
            print(f"Error decrypting token: {e}")

    # Remove duplicates and filter out "error" entries
    decrypted_tokens = [token for token in set(decrypted_tokens) if token != "Error"]

    return decrypted_tokens

def main():
    local = getenv('LOCALAPPDATA')
    roaming = getenv('APPDATA')
    
    paths = {
        'Discord': roaming + '\\discord',
        'Discord Canary': roaming + '\\discordcanary',
        'Discord PTB': roaming + '\\discordptb',
        'Discord Development': roaming + '\\discorddevelopment',
    }
    
    print("Available Discord directories:")
    available_paths = {key: path for key, path in paths.items() if os.path.exists(path)}
    for index, (platform, path) in enumerate(available_paths.items(), start=1):
        print(f"[{index}] {platform} - {path}")

    if not available_paths:
        print("No Discord directories found.")
    else:
        choice = input("Select the directory to check (enter the number): ")
        try:
            choice = int(choice)
            selected_platform = list(available_paths.keys())[choice - 1]
            selected_path = available_paths[selected_platform]
            utils.clear()
            print(f"Selected: {selected_platform} - {selected_path}")
            

            tokens = fetch_tokens(selected_path)
            
            if tokens:
                print("Fetched Tokens:")
                for index, token in enumerate(tokens, start=1):
                    username = info(token)
                    if username:
                        print(f"[{index}] {username} - {token}")
                    else:
                        print(f"[{index}] (Unable to fetch username) - {token}")


                choice = input("Select the token you want to use (enter the number): ")
                try:
                    choice = int(choice)
                    if 1 <= choice <= len(tokens):
                        selected_token = tokens[choice - 1]
                        print(f"You selected: {selected_token}")
                        return selected_token
                    else:
                        print("Invalid choice. Exiting.")
                except ValueError:
                    print("Invalid choice. Exiting.")


            else:
                print("No valid tokens found.")

        except (ValueError, IndexError):
            print("Invalid choice. Exiting.")