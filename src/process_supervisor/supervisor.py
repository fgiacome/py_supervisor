from multiprocessing import Process
from threading import Thread
from typing import Callable
from time import sleep


class Supervisor:
    def __init__(self, process_factory: Callable[[], Process | Thread]):
        self.process_factory = process_factory
        self.process_handle: None | Process | Thread = None
        self.restart = True
        self.failure_callback = None

    def set_failure_callback(self, failure_callback: Callable[[], None]):
        self.failure_callback = failure_callback

    def set_restart(self, restart: bool):
        self.restart = restart

    def start_process(self):
        self.process_handle = self.process_factory()
        self.process_handle.start()

    def _is_process_alive(self) -> bool:
        if self.process_handle is not None:
            return self.process_handle.is_alive()
        return False

    def _invoke_failure_callback(self):
        try:
            if self.failure_callback is not None:
                self.failure_callback()
        except Exception:
            pass

    def check(self):
        if not self._is_process_alive():
            self._invoke_failure_callback()
            if self.restart is True:
                self.start_process()


class SupervisorLoop:
    def __init__(self, check_interval: int):
        self.check_interval = check_interval
        self.stop_callback = None
        self.supervisors: list[Supervisor] = []

    def set_stop_callback(self, stop_callback: Callable[[], bool]):
        self.stop_callback = stop_callback

    def _invoke_stop_callback(self) -> bool:
        if self.stop_callback is not None:
            return self.stop_callback()
        return False

    def start_loop(self):
        while not self._invoke_stop_callback():
            for supervisor in self.supervisors:
                supervisor.check()
            sleep(self.check_interval)
