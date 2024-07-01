import requests
from bs4 import BeautifulSoup

headers = {
        "user-agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
        }

def get_text_if_not(e):
    if e:
        return e.text.strip()
    return None

def color_red(str):
    red_start = "\033[91m"
    red_end = "\033[0m"
    print(f"\t{red_start}{str}{red_end}")

def get_information_of_1xbet(url= "https://1xbet.sn/line/football"):
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        html = response.text
        soup = BeautifulSoup(html, "html5lib")
        competitions = soup.find_all("div", class_="c-events__item")
        seen_matches = set()

        for competition in competitions:
            teams = competition.find_all("span", class_="c-events__team")
            cotes = competition.find_all("span", class_="c-bets__inner")

            if len(teams) == 2 and len(cotes) >= 3:
                team1 = get_text_if_not(teams[0])
                team2 = get_text_if_not(teams[1])
                match = f"{team1} vs {team2}"

                if match not in seen_matches and team1 != "à domicile" and team2 != "à l'extérieur" and team1 != "1ères équipes" and team2 != "2e équipes":
                    seen_matches.add(match)
                    cote_v1 = get_text_if_not(cotes[0])
                    cote_nul = get_text_if_not(cotes[1])
                    cote_v2 = get_text_if_not(cotes[2])

                    print(f"{match}\nV1: {cote_v1}\tNul: {cote_nul}\tV2: {cote_v2}")
                    print('-' * 100)
    else:
        print("Erreur: ", response.status_code)

if __name__ == "__main__":
    get_information_of_1xbet()
