import requests
from bs4 import BeautifulSoup
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
import openai
from openai import OpenAI

TOKEN = "7360818436:AAFfQ7mppswO-jrFNnkBYgwNTn5i9NVpcbg"
OPENAI_API_KEY = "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"

client = OpenAI(api_key=OPENAI_API_KEY)

headers = {
    "user-agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
}

def get_text_if_not(e):
    if e:
        return e.text.strip()
    return None

def get_information_of_1xbet(url="https://1xbet.sn/line/football"):
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        html = response.text
        soup = BeautifulSoup(html, "html5lib")
        competitions = soup.find_all("div", class_="c-events__item")
        seen_matches = set()
        results = []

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

                    results.append(f"{match}\nV1: {cote_v1}\tNul: {cote_nul}\tV2: {cote_v2}\n")
        return "\n\n".join(results)
    else:
        return f"Erreur: {response.status_code}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Welcome to the best Predictor Sporting bet!")
    info = get_information_of_1xbet()

    prompt = f"Based on the following matches information, provide the total number of yellow cards and corners for each match:\n{info}"

    try:
        response = client.chat.completions.create(model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt}
        ])

        bot_reply = response.choices[0].message.content.strip()
        await update.message.reply_text(bot_reply)
    except openai.RateLimitError:
        await update.message.reply_text("Sorry, the service is currently unavailable due to rate limits. Please try again later.")
    except openai.OpenAIError as e:
        await update.message.reply_text(f"An error occurred: {str(e)}")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        """
        Informations
        /start - Start the bot and get latest sporting bet information
        /help - Give informations about the bot
        """
    )

if __name__ == '__main__':
    application = ApplicationBuilder().token(TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))

    application.run_polling()
