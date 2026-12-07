"""Runs inside a workspace; prints {test_id: [status, message]} as JSON on stdout."""
import json, os, sys, unittest

sys.path.insert(0, ".")


class Collect(unittest.TextTestResult):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.out = {}

    def _rec(self, test, status, err=None):
        msg = ""
        if err is not None:
            msg = str(err[1]).strip().splitlines()[0][:160] if str(err[1]).strip() else err[0].__name__
        self.out[test.id()] = [status, msg]

    def addSuccess(self, test):
        super().addSuccess(test); self._rec(test, "passed")

    def addFailure(self, test, err):
        super().addFailure(test, err); self._rec(test, "failed", err)

    def addError(self, test, err):
        super().addError(test, err); self._rec(test, "failed", err)

    def addSkip(self, test, reason):
        super().addSkip(test, reason); self._rec(test, "skipped")


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.discover("tests", top_level_dir=".")
    stream = open(os.devnull, "w")
    result = unittest.TextTestRunner(stream=stream, resultclass=Collect, verbosity=0).run(suite)
    print(json.dumps(result.out))
