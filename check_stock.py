import os
import sys
import requests

API_URL = "https://api.gx.me/me/rewards/game-passes/alias:discord-2026"
CAMPAIGN_URL = "https://gx.me/gx/en-GB/campaigns/discord-2026/"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/157.0.0.0 Safari/537.36 OPR/140.0.0.0"


def send_notifications(text: str) -> None:
    webhook = os.getenv("DISCORD_WEBHOOK_URL", "").strip()
    if webhook:
        r = requests.post(webhook, json={"content": text}, timeout=15)
        print("Discord status:", r.status_code)

    bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if bot_token and chat_id:
        tg_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        r = requests.post(tg_url, json={"chat_id": chat_id, "text": text}, timeout=15)
        print("Telegram status:", r.status_code)


def main() -> None:
    if os.getenv("FORCE_TEST", "").lower() == "true":
        send_notifications("TEST: Opera GX Nitro Stock Monitor (GitHub Actions) is working!")
        return

    r = requests.get(API_URL, headers={"User-Agent": UA}, timeout=15)
    r.raise_for_status()
    data = r.json().get("data") or {}

    active = bool(data.get("active"))
    available = bool(data.get("available"))
    depleted = bool(data.get("onboardingBlockedByDepletion"))

    code_available = False
    for rw in data.get("rewards", []):
        for ri in rw.get("rewardItems", []):
            ocr = ri.get("offerCodeReward") or {}
            if ocr.get("codeAvailableToClaim"):
                code_available = True
                break

    print(
        f"active={active}, available={available}, "
        f"depleted={depleted}, codeAvailableToClaim={code_available}"
    )

    if active and available and not depleted and code_available:
        msg = (
            "@everyone Opera GX Discord Nitro RESTOCKED!\n"
            f"Link: {CAMPAIGN_URL}"
        )
        send_notifications(msg)
    else:
        print("Out of stock.")


if __name__ == "__main__":
    main()
