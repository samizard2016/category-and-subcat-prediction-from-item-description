import asyncio

async def main():
    print("in the main")
    task = asyncio.create_task(another_method())
    await asyncio.sleep(1)
    print('am in the main again')
    await task

async def another_method():
    print('in another')
    await asyncio.sleep(2)

asyncio.run(main())