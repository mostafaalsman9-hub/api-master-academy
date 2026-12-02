"""Executes user Python code for the Code Playground (on-device, Chaquopy)."""
import builtins
import ctypes
import io
import threading
import sys
import time
import traceback

MAX_OUT = 60000
BLOCKED = {"subprocess", "ctypes", "multiprocessing", "pty", "pickle_unsafe"}


class _Timeout(Exception):
    pass


def _limited(buf):
    class W(io.TextIOBase):
        def write(self, s):
            if buf.tell() < MAX_OUT:
                buf.write(s)
            return len(s)

        def flush(self):
            pass
    return W()


def run(code, stdin_text="", timeout=8.0):
    out = io.StringIO()
    stdout_w = _limited(out)
    lines = iter(stdin_text.splitlines())
    deadline = time.time() + float(timeout)

    def fake_input(prompt=""):
        stdout_w.write(str(prompt))
        try:
            v = next(lines)
        except StopIteration:
            raise EOFError("لا توجد مدخلات: اكتب القيم في خانة المدخلات (input) كل قيمة في سطر")
        stdout_w.write(v + "\n")
        return v

    real_import = builtins.__import__

    def guarded_import(name, *a, **k):
        if name.split(".")[0] in BLOCKED:
            raise ImportError("الوحدة '%s' غير مسموحة داخل بيئة التجربة" % name)
        return real_import(name, *a, **k)

    def fake_sleep(s):
        end = min(time.time() + float(s), deadline)
        while time.time() < end:
            real_sleep(0.01)
        if time.time() >= deadline:
            raise _Timeout()

    import os
    real_sleep = time.sleep
    saved = (sys.stdout, sys.stderr, sys.stdin, builtins.input, builtins.__import__, time.sleep,
             getattr(os, "system", None), getattr(os, "popen", None))

    status = "ok"
    err_text = ""
    sys.stdout = sys.stderr = stdout_w
    builtins.input = fake_input
    builtins.__import__ = guarded_import
    time.sleep = fake_sleep
    for n in ("system", "popen"):
        if hasattr(os, n):
            setattr(os, n, lambda *a, **k: (_ for _ in ()).throw(PermissionError("غير مسموح")))
    t0 = time.time()
    box = {}

    def target():
        try:
            compiled = compile(code, "<playground>", "exec")
            exec(compiled, {"__name__": "__main__", "__builtins__": builtins})
        except BaseException as e:  # noqa
            box["exc"] = e
            box["tb"] = traceback.format_exc()

    th = threading.Thread(target=target, daemon=True)
    try:
        th.start()
        th.join(float(timeout))
        if th.is_alive():
            # stop a runaway loop: raise _Timeout inside the worker thread
            for _ in range(50):
                ctypes.pythonapi.PyThreadState_SetAsyncExc(ctypes.c_ulong(th.ident), ctypes.py_object(_Timeout))
                th.join(0.1)
                if not th.is_alive():
                    break
            status = "timeout"
            err_text = "انتهى الوقت المسموح (%.0f ثواني). تأكد من عدم وجود حلقة لا نهائية." % float(timeout)
        elif "exc" in box:
            e = box["exc"]
            if isinstance(e, SystemExit):
                pass
            elif isinstance(e, _Timeout):
                status = "timeout"
                err_text = "انتهى الوقت المسموح (%.0f ثواني)." % float(timeout)
            elif isinstance(e, SyntaxError):
                status = "error"
                err_text = "SyntaxError (خطأ في الصياغة): %s\nالسطر %s" % (e.msg, e.lineno)
            else:
                status = "error"
                keep = [l for l in box["tb"].splitlines() if "runner.py" not in l and "exec(compiled" not in l]
                err_text = "\n".join(keep)
    finally:
        (sys.stdout, sys.stderr, sys.stdin, builtins.input, builtins.__import__, time.sleep, sy, po) = saved
        if sy:
            os.system = sy
        if po:
            os.popen = po
    return {"status": status, "stdout": out.getvalue(), "error": err_text, "ms": int((time.time() - t0) * 1000)}
