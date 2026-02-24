import asyncio
import multiprocessing as mp

from tests.unitary.app.container.context.conftest import ContextTestContainer

container = ContextTestContainer()


def multiple_scopes_in_threads_generate_different_instances_request(shared, index):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    for i in range(0, 10, 2):
        current_index = index + i
        use_case_one = container.use_case_one()
        session_id = loop.run_until_complete(use_case_one(None))
        shared[current_index] = session_id

        current_index = current_index + 1

        use_case_two = container.use_case_two()
        another_session_id = loop.run_until_complete(use_case_two(None))
        shared[current_index] = another_session_id

    loop.close()


def test_multiple_scopes_in_threads_generate_different_instances():

    array = mp.Array('Q', 40)

    processes = []
    for i in range(4):
        p = mp.Process(target=multiple_scopes_in_threads_generate_different_instances_request, args=(array, i * 10))
        p.start()
        processes.append(p)

    for p in processes:
        p.join(timeout=2)

    ids_set = set(array[:])

    assert len(ids_set) == 4
