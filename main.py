import requests
import os
import time
import json
import Modules.TokenGrab as TokenGrab
import Modules.utils as utils

basepath = os.path.dirname(__file__)
configf = utils.configcheck(basepath)

def tokenchoice():
    with open(configf) as f:
        config = json.load(f)
        token = config["LastSession"]["lastdiscordtoken"]
        uselasttokenchoice = input("Previous token found " + token + "\nuse last token? (yes/no) :\n")

        if utils.answerparse(uselasttokenchoice, "no"):
            config["LastSession"]["lastdiscordtoken"] = ""

            with open("Config.json", "w") as cfgen:
                json.dump(config, cfgen, indent=4)
            utils.clear()
            token = TokenGrab.main()
            return token

        elif utils.answerparse(uselasttokenchoice, "yes"):
            utils.clear()
            #print("Previous token selected : "+token[0])
            return token
        else:
            utils.clear()
            print("Invalid choice, please try again")
            tokenchoice()

def tokenload():
    with open(configf) as f:
        config = json.load(f)
        if config["LastSession"]["lastdiscordtoken"] == "":

            token = TokenGrab.main()
            config["LastSession"]["lastdiscordtoken"] = token

            with open("Config.json", "w") as cfgen:
                json.dump(config, cfgen, indent=4)
            return token
        else:
            token = tokenchoice()
            return token



def main():
    utils.clear()

    muteunmute = input("Mute or Unmute servers?:\n")
    mute = False
    if utils.answerparse(muteunmute, "mute"):
        mute = True
    elif utils.answerparse(muteunmute, "unmute"):
        mute = False
        utils.clear()
    else:
        utils.clear()
        print("Invalid choice, please try again")
        time.sleep(0.5)

    # Load excludes
    with open(f"{basepath}/Excludes/excludeid.json", "r") as f:
        excluded_data = json.load(f)

    excluded_ids = excluded_data["excludedids"]

    token = tokenload()
    token = str(token)

    allChecked = {
        "message_notifications": 2,
        "suppress_everyone": True,
        "suppress_roles": True,
        "notify_highlights": 1,
        "mute_scheduled_events": True,
        "mobile_push": True,
        "mute_config": {
            "end_time": None,
            "selected_time_window": -1,
        },
        "muted": True
    }
    allUnchecked = {
        "message_notifications": 0,
        "suppress_everyone": False,
        "notify_highlights": 2,
        "mute_scheduled_events": False,
        "suppress_roles": False,
        "mobile_push": False,
        "muted": False
    }

    settings = allChecked if mute else allUnchecked

    headers = {
        "Authorization": token,
        "Content-Type": "application/json"
    }

    guilds_url = "https://discord.com/api/v9/users/@me/guilds"
    response = requests.get(guilds_url, headers=headers)

    if response.status_code != 200:
        print(f"Failed to fetch guilds: {response.status_code}")
        print(response.text)
        return

    guilds = response.json()


    for guild in guilds:
        utils.clear()
        guild_id = guild["id"]

        if guild_id in excluded_ids:
            print(f"Skipping guild: {guild['name']} (ID: {guild_id})")
            continue

        settings_url = f"https://discord.com/api/v9/users/@me/guilds/{guild_id}/settings"

        response = requests.patch(settings_url, headers=headers, json=settings)
        if response.status_code == 200:
            print(f"Updated {guild['name']} (Muted: {mute})")
        else:
            print(f"Failed to update {guild['name']}")
            print(f"Status Code {response.status_code}, Response {response.text}")

        time.sleep(0.5)

if __name__ == '__main__':
    main()
