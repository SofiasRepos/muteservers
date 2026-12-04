import datetime
import Modules.utils as utils

def main():
    HourEmojis = dict({
        "0": "🕛",
        "1": "🕐",
        "2": "🕑",
        "3": "🕒",
        "4": "🕓",
        "5": "🕔",
        "6": "🕕",
        "7": "🕖",
        "8": "🕗",
        "9": "🕘",
        "10": "🕙",
        "11": "🕚",
        "12": "🕛"
    })
        

    now = datetime.datetime.now()
    local_now = now.astimezone()
    local_tz = local_now.tzinfo
    local_tzname = local_tz.tzname(local_now)

    time = now.strftime("%H:%M")
    timezone = utils.abv(local_tzname)
    statustime = (time + " " + timezone)

    hour = int(now.strftime("%H"))

    if hour > 12:
        HourEmoji = HourEmojis[str(hour-12)]
    else:
        HourEmoji = HourEmojis[str(hour)]
    return statustime, HourEmoji