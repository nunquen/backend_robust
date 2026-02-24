import asyncio


def test_multiple_scopes_in_asyncio_generate_different_instances(container):

    generated_sessions = set()

    async def request():
        for _ in range(10):
            use_case_one = container.use_case_one()
            session_id = await use_case_one(None)
            generated_sessions.update({session_id})

            use_case_two = container.use_case_two()
            another_session_id = await use_case_two(None)
            generated_sessions.update({another_session_id})

    loop = asyncio.new_event_loop()

    for _ in range(4):
        loop.run_until_complete(request())

    assert len(generated_sessions) == 4
