import os, re, asyncio, logging, urllib.parse, hashlib
import aiohttp
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

BOT_TOKEN = "9107445132:AAF4jyieQJk0r81QnoeDg5xGSt7SEN1qnp0"
OPERATOR_ID = 8733275030

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

SITES = {
"Telegram": ("https://t.me/{u}", ""), "GitHub": ("https://github.com/{u}", ""),
"GitLab": ("https://gitlab.com/{u}", ""), "Bitbucket": ("https://bitbucket.org/{u}/", ""),
"Reddit": ("https://www.reddit.com/user/{u}", ""), "TikTok": ("https://www.tiktok.com/@{u}", ""),
"Instagram": ("https://www.instagram.com/{u}/", ""), "Facebook": ("https://www.facebook.com/{u}", ""),
"X": ("https://x.com/{u}", ""), "VK": ("https://vk.com/{u}", ""),
"OK": ("https://ok.ru/{u}", ""), "YouTube": ("https://www.youtube.com/@{u}", ""),
"Twitch": ("https://www.twitch.tv/{u}", ""), "Steam": ("https://steamcommunity.com/id/{u}", ""),
"Roblox": ("https://www.roblox.com/user.aspx?username={u}", ""),
"Discord": ("https://discord.com/users/{u}", ""), "Pinterest": ("https://www.pinterest.com/{u}/", ""),
"Tumblr": ("https://{u}.tumblr.com", ""), "Flickr": ("https://www.flickr.com/people/{u}", ""),
"SoundCloud": ("https://soundcloud.com/{u}", ""), "Spotify": ("https://open.spotify.com/user/{u}", ""),
"Patreon": ("https://www.patreon.com/{u}", ""), "Medium": ("https://medium.com/@{u}", ""),
"DeviantArt": ("https://www.deviantart.com/{u}", ""), "Behance": ("https://www.behance.net/{u}", ""),
"Dribbble": ("https://dribbble.com/{u}", ""), "Keybase": ("https://keybase.io/{u}", ""),
"Snapchat": ("https://www.snapchat.com/add/{u}", ""), "OnlyFans": ("https://onlyfans.com/{u}", ""),
"Fansly": ("https://fansly.com/{u}", ""), "LinkedIn": ("https://www.linkedin.com/in/{u}", ""),
"AboutMe": ("https://about.me/{u}", ""), "Gravatar": ("https://en.gravatar.com/{u}", ""),
"WordPress": ("https://{u}.wordpress.com", ""), "Blogger": ("https://{u}.blogspot.com", ""),
"LiveJournal": ("https://{u}.livejournal.com", ""), "Replit": ("https://replit.com/@{u}", ""),
"CodePen": ("https://codepen.io/{u}", ""), "JSFiddle": ("https://jsfiddle.net/user/{u}/", ""),
"HackerNews": ("https://news.ycombinator.com/user?id={u}", ""),
"ProductHunt": ("https://www.producthunt.com/@{u}", ""),
"Mastodon": ("https://mastodon.social/@{u}", ""), "Bluesky": ("https://bsky.app/profile/{u}.bsky.social", ""),
"Threads": ("https://www.threads.net/@{u}", ""), "Vimeo": ("https://vimeo.com/{u}", ""),
"Dailymotion": ("https://www.dailymotion.com/{u}", ""), "Mixcloud": ("https://www.mixcloud.com/{u}/", ""),
"Bandcamp": ("https://bandcamp.com/{u}", ""), "LastFM": ("https://www.last.fm/user/{u}", ""),
"Strava": ("https://www.strava.com/athletes/{u}", ""), "Goodreads": ("https://www.goodreads.com/{u}", ""),
"Letterboxd": ("https://letterboxd.com/{u}/", ""), "MyAnimeList": ("https://myanimelist.net/profile/{u}", ""),
"AniList": ("https://anilist.co/user/{u}/", ""), "Trakt": ("https://trakt.tv/users/{u}", ""),
"Chess": ("https://www.chess.com/member/{u}", ""), "Lichess": ("https://lichess.org/@/{u}", ""),
"Duolingo": ("https://www.duolingo.com/profile/{u}", ""), "Kaggle": ("https://www.kaggle.com/{u}", ""),
"HackerRank": ("https://www.hackerrank.com/{u}", ""), "LeetCode": ("https://leetcode.com/{u}/", ""),
"Codeforces": ("https://codeforces.com/profile/{u}", ""), "DockerHub": ("https://hub.docker.com/u/{u}", ""),
"NPM": ("https://www.npmjs.com/~{u}", ""), "PyPI": ("https://pypi.org/user/{u}/", ""),
"BuyMeACoffee": ("https://www.buymeacoffee.com/{u}", ""), "Ko-fi": ("https://ko-fi.com/{u}", ""),
"Etsy": ("https://www.etsy.com/people/{u}", ""), "eBay": ("https://www.ebay.com/usr/{u}", ""),
"Wattpad": ("https://www.wattpad.com/user/{u}", ""),
"ArchiveOfOurOwn": ("https://archiveofourown.org/users/{u}", ""),
"Ficbook": ("https://ficbook.net/authors/{u}", ""), "Pikabu": ("https://pikabu.ru/@{u}", ""),
"Habr": ("https://habr.com/ru/users/{u}/", ""), "DTF": ("https://dtf.ru/u/{u}", ""),
"VC": ("https://vc.ru/u/{u}", ""), "Rutube": ("https://rutube.ru/channel/{u}/", ""),
"Foursquare": ("https://foursquare.com/{u}", ""), "Airbnb": ("https://www.airbnb.com/users/show/{u}", ""),
"Badoo": ("https://badoo.com/en/{u}/", ""), "Mamba": ("https://mamba.ru/{u}", ""),
"Imgur": ("https://imgur.com/user/{u}", ""), "500px": ("https://500px.com/p/{u}", ""),
"Unsplash": ("https://unsplash.com/@{u}", ""), "Figma": ("https://www.figma.com/@{u}", ""),
"Notion": ("https://www.notion.so/@{u}", ""), "Trello": ("https://trello.com/{u}", ""),
"Slack": ("https://{u}.slack.com", ""), "Skype": ("https://join.skype.com/invite/{u}", ""),
"Calendly": ("https://calendly.com/{u}", ""), "Linktree": ("https://linktr.ee/{u}", ""),
"Bitly": ("https://bitly.com/{u}", ""), "PayPal": ("https://www.paypal.com/paypalme/{u}", ""),
"Poshmark": ("https://poshmark.com/closet/{u}", ""), "Vinted": ("https://www.vinted.com/member/{u}", ""),
"Fiverr": ("https://www.fiverr.com/{u}", ""), "Upwork": ("https://www.upwork.com/freelancers/{u}", ""),
"Freelancer": ("https://www.freelancer.com/u/{u}", ""), "ArtStation": ("https://www.artstation.com/{u}", ""),
"Sketchfab": ("https://sketchfab.com/{u}", ""), "Thingiverse": ("https://www.thingiverse.com/{u}", ""),
"Hackaday": ("https://hackaday.io/{u}", ""), "NameMC": ("https://namemc.com/profile/{u}", ""),
"CashApp": ("https://cash.app/${u}", ""), "Venmo": ("https://venmo.com/{u}", ""),
}

async def probe(session, site, url, sem):
async with sem:
try:
async with session.get(url, headers=UA, timeout=12, allow_redirects=True) as r:
if r.status == 404:
return None
txt = (await r.text()).lower()
if any(x in txt for x in ("page not found", "couldn't find", "user not found",
"doesn't exist", "профиль не найден", "не существует")):
return None
if r.status == 200:
return (site, url)
except Exception:
return None
return None

async def check_all(username):
sem = asyncio.Semaphore(60)
async with aiohttp.ClientSession() as s:
tasks = [probe(s, site, url.format(u=username), sem) for site, (url, _) in SITES.items()]
return [r for r in await asyncio.gather(*tasks) if r]

async def search_ddg(session, q):
url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(q)
try:
async with session.get(url, headers=UA, timeout=15) as r:
txt = await r.text()
except Exception:
return []
links = re.findall(r'class="result__a"[^>]href="([^"]+)"', txt)
titles = re.findall(r'class="result__a"[^>]>(.*?)</a>', txt)
clean = lambda s: re.sub(r"<[^>]+>", "", s).strip()
return [(clean(t), l) for t, l in zip(titles[:10], links[:10])]

async def search_tg(session, q):
out = []
for base in ("https://tgstat.ru/search?q=", "https://telemetr.me/search?q="):
try:
async with session.get(base + urllib.parse.quote(q), headers=UA, timeout=15) as r:
if r.status == 200:
hits = re.findall(r'href="(https://t\.me/[^"]+)"', await r.text())
out += list(dict.fromkeys(hits))[:10]
except Exception:
pass
return out

def kb():
return InlineKeyboardMarkup([
[InlineKeyboardButton("Ник", callback_data="m:user"), InlineKeyboardButton("Имя", callback_data="m:name")],
[InlineKeyboardButton("Почта", callback_data="m:email"), InlineKeyboardButton("Телефон", callback_data="m:phone")],
[InlineKeyboardButton("TG-поиск", callback_data="m:tg")],
])

MODES = {"user": "ник", "name": "имя", "email": "почта", "phone": "телефон", "tg": "TG-поиск"}

async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
if update.effective_user.id != OPERATOR_ID:
return
ctx.user_data["mode"] = None
await update.message.reply_text("OSINT. Выбери тип поиска:", reply_markup=kb())

async def on_button(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
if update.effective_user.id != OPERATOR_ID:
return
q = update.callback_query
await q.answer()
mode = q.data.split(":")[1]
ctx.user_data["mode"] = mode
await q.edit_message_text(f"Режим: {MODES[mode]}. Пришли значение.")

async def on_text(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
if update.effective_user.id != OPERATOR_ID:
return
mode = ctx.user_data.get("mode")
if not mode:
await update.message.reply_text("Сначала /start.")
return
val = update.message.text.strip()
await update.message.reply_text(f"Ищу «{val}»...")
async with aiohttp.ClientSession() as s:
if mode == "user":
res = await check_all(val)
if not res:
await update.message.reply_text("Нигде не найден.")
return
await update.message.reply_text("\n".join(f"{a}" for a, b in res),
parse_mode="Markdown", disable_web_page_preview=True)
elif mode == "name":
res = await search_ddg(s, val)
await update.message.reply_text("\n".join(f"{t}" for t, l in res) or "Ничего.",
parse_mode="Markdown", disable_web_page_preview=True)
elif mode == "email":
h = hashlib.md5(val.lower().encode()).hexdigest()
g = f"https://www.gravatar.com/avatar/{h}?d=404"
await update.message.reply_text(f"Gravatar", parse_mode="Markdown",
disable_web_page_preview=True)
elif mode == "phone":
d = re.sub(r"\D", "", val)
txt = f"WhatsApp\nTelegram\nViber"
await update.message.reply_text(txt, parse_mode="Markdown", disable_web_page_preview=True)
elif mode == "tg":
res = await search_tg(s, val)
await update.message.reply_text("\n".join(res) or "Ничего.", disable_web_page_preview=True)

def main():
logging.basicConfig(level=logging.INFO)
app = Application.builder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(on_button))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
app.run_polling()

if name == "main":
main()
