"""PharmaMind CLI for database management and utilities."""

import argparse
import sys


def main():
    parser = argparse.ArgumentParser(description="PharmaMind CLI")
    subparsers = parser.add_subparsers(dest="command")

    # Database commands
    db_parser = subparsers.add_parser("db", help="Database operations")
    db_sub = db_parser.add_subparsers(dest="db_command")
    db_sub.add_parser("init", help="Initialize database tables")
    db_sub.add_parser("seed", help="Seed database with demo data")
    db_sub.add_parser("reset", help="Drop and recreate all tables")

    # Server commands
    serve_parser = subparsers.add_parser("serve", help="Start the API server")
    serve_parser.add_argument("--host", default="0.0.0.0")
    serve_parser.add_argument("--port", type=int, default=8000)
    serve_parser.add_argument("--reload", action="store_true")

    args = parser.parse_args()

    if args.command == "db":
        _handle_db(args)
    elif args.command == "serve":
        _handle_serve(args)
    else:
        parser.print_help()


def _handle_db(args):
    import asyncio

    if args.db_command == "init":
        print("Initializing database...")
        asyncio.run(_init_db())
        print("Database initialized.")
    elif args.db_command == "seed":
        print("Seeding database with demo data...")
        asyncio.run(_seed_db())
        print("Database seeded.")
    elif args.db_command == "reset":
        print("Resetting database...")
        asyncio.run(_reset_db())
        print("Database reset.")


async def _init_db():
    from pharmamind.database import engine
    from pharmamind.models.base import Base

    # Import all models so they register with Base
    import pharmamind.models  # noqa: F401

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def _reset_db():
    from pharmamind.database import engine
    from pharmamind.models.base import Base

    import pharmamind.models  # noqa: F401

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)


async def _seed_db():
    from pharmamind.database import async_session
    from pharmamind.models.users import Organization, User, UserRole
    from pharmamind.auth.security import hash_password

    async with async_session() as session:
        org = Organization(
            name="PharmaCorp Demo",
            slug="pharmacorp-demo",
            industry="pharma",
            tier="enterprise",
        )
        session.add(org)
        await session.flush()

        user = User(
            email="demo@pharmacorp.com",
            hashed_password=hash_password("demo123"),
            full_name="Dr. Demo User",
            role=UserRole.ADMIN,
            organization_id=org.id,
        )
        session.add(user)
        await session.commit()
        print(f"Created demo user: demo@pharmacorp.com / demo123")


def _handle_serve(args):
    import uvicorn

    uvicorn.run(
        "pharmamind.main:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
    )


if __name__ == "__main__":
    main()
