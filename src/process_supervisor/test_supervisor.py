from .supervisor import Supervisor

def test_supervisor():
    from multiprocessing import Process
    from multiprocessing import Queue
    from queue import Empty
    from time import sleep

    q = Queue()
    def t():
        q.put(1)
        while True:
            raise RuntimeError()

    supervisor = Supervisor(lambda: Process(target=t))
    supervisor.start_process()
    n_starts = 0
    for _ in range(10):
        supervisor.check()
        sleep(0.01)
        try:
            while True:
                v = q.get_nowait()
                n_starts += v
        except Empty:
            pass
    supervisor.process_handle.terminate()  # type: ignore
    assert n_starts == 10
