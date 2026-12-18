import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from client_environment import isolated_environment


class ClientEnvironmentTest(unittest.TestCase):
    def test_child_has_runtime_context_without_ambient_authority(self):
        blocked = ['HOME', 'CODEX_HOME', 'CLAUDE_CONFIG_DIR', 'AWS_PROFILE', 'AWS_SHARED_CREDENTIALS_FILE',
                   'VAULT_ADDR', 'SSH_AUTH_SOCK', 'HTTPS_PROXY', 'NODE_OPTIONS', 'PYTHONPATH', 'GIT_CONFIG_GLOBAL',
                   'UNRECOGNIZED_AUTH_CONTEXT']
        parent = {name: 'synthetic-authority-canary' for name in blocked}
        parent.update(PATH=os.environ['PATH'], LANG='C')
        script = 'import os,json; print(json.dumps({"names":list(os.environ),"path":os.environ.get("PATH"),"language":os.environ.get("LANG")}))'
        result = subprocess.run([sys.executable, '-c', script], env=isolated_environment(parent), capture_output=True, text=True, check=True)
        child = json.loads(result.stdout)
        self.assertFalse(set(blocked).intersection(child['names']))
        self.assertEqual(child['path'], parent['PATH'])
        self.assertEqual(child['language'], 'C')

    def test_cli_failure_does_not_print_raw_output(self):
        (ROOT / '.tmp').mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=ROOT / '.tmp') as directory:
            executable = Path(directory) / 'codex'
            executable.write_text('#!' + sys.executable + '\nimport sys\nsys.stderr.write("synthetic-raw-authority-marker")\nraise SystemExit(7)\n')
            executable.chmod(0o700)
            environment = isolated_environment(os.environ)
            environment['PATH'] = str(directory) + os.pathsep + environment['PATH']
            result = subprocess.run([sys.executable, str(ROOT / 'scripts/client_smoke.py')], cwd=ROOT,
                                    env=environment, capture_output=True, text=True, timeout=30)
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn('synthetic-raw-authority-marker', result.stdout + result.stderr)
            self.assertIn('codex command failed', result.stdout + result.stderr)


if __name__ == '__main__':
    unittest.main()
