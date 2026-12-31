"""Keep failure evidence from temporary instruction-fragment directories."""

from contextlib import contextmanager
import sys


@contextmanager
def log_failed_receipt(path):
    try:
        yield
    except ValueError:
        # The launcher's short error excerpt omits solver statuses and
        # timings. Copy the complete receipt to the private workspace log.
        if path.is_file():
            print(path.read_text(errors="replace").strip(), file=sys.stderr, flush=True)
        raise
