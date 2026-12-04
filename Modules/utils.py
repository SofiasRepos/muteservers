import os
import json

def configcheck(basepath):
    if os.path.exists(f'{basepath}/Config.json') :
        print("config exists, continuing. \n")
        return f'{basepath}/Config.json'
    else:
        configtemplate = {
            "LastSession": {
                "lastdiscordtoken": ""
            },
            "UsePreviousTokenByDefault": "false"
        }

        with open(f"{basepath}/Config.json", "a") as cfgen:
            json.dump(configtemplate, cfgen)
        return f'{basepath}/Config.json'

def answerparse(input, answer):
    input = input.lower().strip()
    answer = answer.lower().strip()
    return answer.startswith(input)

def abv(input_string):
    # Split the string into words
    words = input_string.split()
    # Get the first letter of each word
    abbreviation = ''.join(word[0].upper() for word in words if word)  # Ensures non-empty words
    return abbreviation

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def gettopjson(json_data):
    if isinstance(json_data, str):
        data = json.loads(json_data)
    else:
        data = json_data

    return list(data.keys())

def minimumset(value, minimum):
    
    return max(value,minimum)