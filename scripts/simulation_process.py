"""Run a simulator with a live log and an optional wall-clock deadline."""
import re
import subprocess
import time


def _stop(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def _progress(log_path, elapsed, stop_time):
    # Read only the tail; progress records can be separated by carriage returns.
    with log_path.open('rb') as stream:
        stream.seek(0, 2)
        stream.seek(max(0, stream.tell()-8192))
        tail = stream.read().decode(errors='replace')
    values = re.findall(r'Reference value\s*:\s*([\d.eE+\-]+)', tail)
    detail = ''
    if values:
        try:
            simulated = float(values[-1])
            detail = f'; latest simulated time {simulated*1000:.3f} ms'
            if stop_time is not None:
                detail += f' / {stop_time*1000:.3f} ms'
        except ValueError:
            pass
    print(f'  {log_path.parent.name}: {elapsed:.0f} s elapsed{detail}', flush=True)


def run_logged(command, work, timeout=0, progress_interval=30, stop_time=None):
    """Return (exit code, log text). timeout=0 means no automatic time limit.

    File redirection preserves ngspice output even on timeout or interruption,
    and avoids holding the full live log in a subprocess capture buffer.
    """
    log_path = work / 'ngspice.log'
    print(f'  Live log: {log_path}', flush=True)
    start = time.monotonic()
    with log_path.open('w') as stream:
        process = subprocess.Popen(command, cwd=work, stdout=stream, stderr=subprocess.STDOUT)
        try:
            while process.poll() is None:
                elapsed = time.monotonic()-start
                remaining = timeout-elapsed if timeout else None
                if remaining is not None and remaining <= 0:
                    _stop(process)
                    raise SystemExit(
                        f'ngspice reached the requested {timeout:g} s limit. '
                        f'Partial output is saved in {log_path}.\n'
                        'Rerun with a larger --timeout-seconds value or 0 for no limit. '
                        'This timeout alone does not indicate a convergence failure.')
                wait = min(progress_interval, remaining) if remaining is not None else progress_interval
                try:
                    process.wait(timeout=wait)
                except subprocess.TimeoutExpired:
                    _progress(log_path, time.monotonic()-start, stop_time)
        except KeyboardInterrupt:
            _stop(process)
            raise SystemExit(f'Interrupted; ngspice stopped. Partial log: {log_path}') from None
        except BaseException:
            _stop(process)
            raise
    print(f'  ngspice exited with code {process.returncode} after {time.monotonic()-start:.1f} s.', flush=True)
    return process.returncode, log_path.read_text(errors='replace')
