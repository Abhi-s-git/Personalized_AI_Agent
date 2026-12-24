import asyncio

from automation.desktop_service import DesktopService


async def main():

    service = DesktopService()

    try:

        await service.ensure_started()

        print("\n====================================")
        print("    CHARLIE DESKTOP AUTOMATION")
        print("====================================")
        print("Enter a desktop command.")
        print("Type 'exit' to stop.\n")

        while True:

            command = await asyncio.to_thread(
                input,
                "\nYou: "
            )

            command = command.strip()

            if command.lower() in ("exit", "quit"):
                break

            if not command:
                continue

            response = await service.execute(command)

            print(f"\nCharlie: {response}")

    finally:

        await service.shutdown()
        
if __name__ == "__main__":

    asyncio.run(main())