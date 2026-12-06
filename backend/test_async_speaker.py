import asyncio

from voice.speaker import CharlieSpeaker


async def main():

    speaker = CharlieSpeaker()

    print("Testing first response...")

    await asyncio.to_thread(
        speaker.speak,
        "Hello. I am Agent Charlie."
    )

    await asyncio.sleep(1)

    print("Testing second response...")

    await asyncio.to_thread(
        speaker.speak,
        "My asynchronous voice system is working."
    )

    await asyncio.sleep(1)

    print("Testing third response...")

    await asyncio.to_thread(
        speaker.speak,
        "I am ready to execute your commands."
    )

    print("All tests completed.")


if __name__ == "__main__":

    asyncio.run(main())