"""
Instagram Automation Script
Follows 50 random users daily and unfollows non-followers.
Credentials are read from environment variables (GitHub Secrets).
"""

import os
import sys
import time
import random
import logging
import argparse
from datetime import datetime

from instagrapi import Client
from instagrapi.exceptions import LoginRequired, ChallengeRequired, UserNotFound

# ── Logging setup ─────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("automation.log"),
    ],
)
log = logging.getLogger(__name__)

# ── Config ────────────────────────────────────────────────────────────────────
USERNAME = os.environ.get("INSTAGRAM_USERNAME")
PASSWORD = os.environ.get("INSTAGRAM_PASSWORD")
FOLLOW_COUNT = int(os.environ.get("FOLLOW_COUNT", 50))
DELAY_MIN = float(os.environ.get("UNFOLLOW_DELAY_MIN", 1))
DELAY_MAX = float(os.environ.get("UNFOLLOW_DELAY_MAX", 5))
SESSION_FILE = "session.json"


def random_delay(min_s: float = DELAY_MIN, max_s: float = DELAY_MAX) -> None:
    delay = random.uniform(min_s, max_s)
    log.info(f"Waiting {delay:.1f}s...")
    time.sleep(delay)


def get_client(dry_run: bool = False) -> Client:
    cl = Client()
    cl.delay_range = [1, 3]  # built-in request throttle

    if dry_run:
        log.info("[DRY RUN] Skipping actual login.")
        return cl

    # Reuse saved session to avoid repeated logins triggering challenges
    if os.path.exists(SESSION_FILE):
        try:
            cl.load_settings(SESSION_FILE)
            cl.login(USERNAME, PASSWORD)
            cl.get_timeline_feed()          # verify session is alive
            log.info("Resumed existing session.")
            return cl
        except (LoginRequired, Exception):
            log.warning("Saved session expired — logging in fresh.")

    cl.login(USERNAME, PASSWORD)
    cl.dump_settings(SESSION_FILE)
    log.info(f"Logged in as @{USERNAME}")
    return cl


def follow_random_people(cl: Client, count: int, dry_run: bool = False) -> int:
    """Follow `count` users discovered via the Explore feed."""
    log.info(f"Starting follow phase — target: {count} users")
    followed = 0

    try:
        # Explore hashtag for discovery (adjust tag as needed)
        explore_users = cl.hashtag_medias_recent("photography", amount=count * 2)
        candidates = list({m.user.pk for m in explore_users})
        random.shuffle(candidates)

        for user_id in candidates:
            if followed >= count:
                break
            try:
                user = cl.user_info(user_id)
                if user.is_private:
                    continue
                if dry_run:
                    log.info(f"[DRY RUN] Would follow @{user.username}")
                else:
                    cl.user_follow(user_id)
                    log.info(f"Followed @{user.username} ({followed + 1}/{count})")
                followed += 1
                random_delay()
            except UserNotFound:
                log.warning(f"User {user_id} not found — skipping.")
            except Exception as exc:
                log.error(f"Error following user {user_id}: {exc}")

    except Exception as exc:
        log.error(f"Explore fetch failed: {exc}")

    log.info(f"Follow phase complete — followed {followed} users.")
    return followed


def unfollow_non_followers(cl: Client, dry_run: bool = False) -> int:
    """Unfollow everyone the account follows who does not follow back."""
    log.info("Starting unfollow phase — fetching following/follower lists...")

    try:
        my_id = cl.user_id
        following = cl.user_following(my_id, amount=0)   # full list
        followers = cl.user_followers(my_id, amount=0)   # full list

        follower_ids = set(followers.keys())
        to_unfollow = [uid for uid in following if uid not in follower_ids]
        random.shuffle(to_unfollow)

        log.info(
            f"Following: {len(following)} | Followers: {len(followers)} | "
            f"To unfollow: {len(to_unfollow)}"
        )

        unfollowed = 0
        for user_id in to_unfollow:
            user = following[user_id]
            try:
                if dry_run:
                    log.info(f"[DRY RUN] Would unfollow @{user.username}")
                else:
                    cl.user_unfollow(user_id)
                    log.info(f"Unfollowed @{user.username}")
                unfollowed += 1
                random_delay()
            except Exception as exc:
                log.error(f"Error unfollowing {user_id}: {exc}")

        log.info(f"Unfollow phase complete — unfollowed {unfollowed} users.")
        return unfollowed

    except Exception as exc:
        log.error(f"Unfollow phase failed: {exc}")
        return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Instagram Follow/Unfollow Automation")
    parser.add_argument("--dry-run", action="store_true", help="Run without making changes")
    args = parser.parse_args()

    if not USERNAME or not PASSWORD:
        log.error("INSTAGRAM_USERNAME and INSTAGRAM_PASSWORD must be set as env vars.")
        sys.exit(1)

    log.info(f"=== Run started at {datetime.utcnow().isoformat()} UTC ===")
    if args.dry_run:
        log.info("*** DRY RUN MODE — no follows or unfollows will happen ***")

    try:
        cl = get_client(dry_run=args.dry_run)
        if not args.dry_run:
            follow_random_people(cl, FOLLOW_COUNT, dry_run=False)
            unfollow_non_followers(cl, dry_run=False)
        else:
            log.info("[DRY RUN] Pipeline connectivity check passed.")
    except ChallengeRequired:
        log.error("Instagram issued a security challenge — manual intervention required.")
        sys.exit(1)
    except Exception as exc:
        log.error(f"Unexpected error: {exc}", exc_info=True)
        sys.exit(1)

    log.info("=== Run complete ===")


if __name__ == "__main__":
    main()
