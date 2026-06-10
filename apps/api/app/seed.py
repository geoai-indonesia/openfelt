"""Seed demo users + a sample map (OF-S1-1 `make seed`).

Demo login after seeding:  maya@openfelt.dev / openfelt123
Run after migrations have created the schema (the Makefile does this for you).

Note: the PRD/story also calls for a *sample dataset*. The Dataset/Feature
store lands in Sprint 3 (ingest); this seed will be extended to load a clearly
licensed sample dataset then. Flagged in docs/PROGRESS.md.
"""

import asyncio

from .db import SessionLocal
from .models.map import Map
from .security.passwords import hash_password
from .services.bootstrap import create_user_with_org, get_user_by_email, primary_org_id

DEMO_USERS = [
    ("Maya Analyst", "maya@openfelt.dev"),
    ("Diego GIS", "diego@openfelt.dev"),
]
DEMO_PASSWORD = "openfelt123"


async def seed() -> None:
    async with SessionLocal() as db:
        for name, email in DEMO_USERS:
            if await get_user_by_email(db, email):
                continue
            user = await create_user_with_org(
                db, email=email, name=name, password_hash=hash_password(DEMO_PASSWORD)
            )
            org_id = await primary_org_id(db, user)
            db.add(Map(org_id=org_id, owner_id=user.id, title=f"{name.split()[0]}'s first map"))
        await db.commit()
    print(f"Seed complete. Demo login: {DEMO_USERS[0][1]} / {DEMO_PASSWORD}")


def main() -> None:
    asyncio.run(seed())


if __name__ == "__main__":
    main()
