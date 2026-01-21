import logging
import threading

class ThreadErrorCatcher(logging.Handler):
    def __init__(self, target_thread_id: int):
        super().__init__(level=logging.ERROR)
        self.target_thread_id = target_thread_id
        self.had_error = False
        self.records = []

    def emit(self, record: logging.LogRecord):
        # Only count records from this thread
        if record.thread == self.target_thread_id:
            self.had_error = True
            self.records.append(record)

