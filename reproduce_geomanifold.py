"""Run: python reproduce_geomanifold.py

Requires Python 3.12+, internet access, and the ability to create a venv.
Downloads a pinned public research snapshot and pinned PyPI dependencies into a
temporary environment. Saves logs/results to ./geomanifold-reproduction-output.
No production data or keys are used. See the published threat model for scope.
"""
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import venv
import zipfile

COMMIT = '75ded21a23f4a7aecc2030c18326faf2a2b899b1'
BASE = 'https://raw.githubusercontent.com/johnwintersjw-ops/geomanifold-research-prototype/' + COMMIT + '/'
FILES = {
    'GeoManifold_Public_Review.zip': '90e9f631f85e328dc55fb5d6176e3d56206f89d515e74cf9e483cf8472d38740',
    'test_clone_race.py': '1176a73c4246c14ced33b978432979202f75c5908093fdbddfb0219cf717065d',
}


def run(command, cwd, log):
    print('Running:', ' '.join(map(str, command)), flush=True)
    with log.open('w', encoding='utf-8') as stream:
        result = subprocess.run(command, cwd=cwd, stdout=stream,
                                stderr=subprocess.STDOUT, text=True)
    if result.returncode:
        raise RuntimeError('Command failed; inspect ' + str(log))


def main():
    if sys.version_info < (3, 12):
        raise RuntimeError('Python 3.12 or newer is required.')
    parent = Path.cwd() / 'geomanifold-reproduction-output'
    parent.mkdir(exist_ok=True)
    output = Path(tempfile.mkdtemp(prefix='run-', dir=parent))
    print('Evidence directory:', output, flush=True)
    with tempfile.TemporaryDirectory(prefix='geomanifold-review-') as temporary:
        work = Path(temporary)
        for name, expected in FILES.items():
            print('Downloading pinned file:', name, flush=True)
            request = urllib.request.Request(BASE + name, headers={'User-Agent': 'GeoManifold-Reproducer/1.0'})
            with urllib.request.urlopen(request, timeout=90) as response:
                content = response.read(20 * 1024 * 1024 + 1)
            if len(content) > 20 * 1024 * 1024:
                raise RuntimeError('Download exceeds size limit: ' + name)
            if hashlib.sha256(content).hexdigest() != expected:
                raise RuntimeError('SHA-256 mismatch: ' + name)
            (work / name).write_bytes(content)
        source = work / 'source'
        source.mkdir()
        with zipfile.ZipFile(work / 'GeoManifold_Public_Review.zip') as archive:
            if sum(info.file_size for info in archive.infolist()) > 50 * 1024 * 1024:
                raise RuntimeError('Source archive exceeds extraction limit.')
            for info in archive.infolist():
                target = (source / info.filename).resolve()
                if not target.is_relative_to(source.resolve()):
                    raise RuntimeError('Unsafe archive path.')
            archive.extractall(source)
        candidates = list(source.rglob('run_checks.py'))
        if len(candidates) != 1:
            raise RuntimeError('Expected one source entrypoint.')
        project = candidates[0].parent
        environment = work / 'venv'
        print('Creating isolated Python environment.', flush=True)
        venv.EnvBuilder(with_pip=True).create(environment)
        python = environment / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
        run([str(python), '-m', 'pip', '--disable-pip-version-check', 'install',
             '-r', str(project / 'requirements.txt')], project, output / 'dependencies.log')
        run([str(python), str(project / 'run_checks.py')], project, output / 'baseline-suite.log')
        run([str(python), str(work / 'test_clone_race.py'), str(project)],
            work, output / 'clone-race.log')
        report = json.loads((work / 'clone-race-results.json').read_text())
        assert report['passed'] == 10 and len(report['trials']) == 10
        assert all(t['real_openings'] == 1 and t['loser_crypto_calls'] == 0
                   and t['receipt_verified'] and t['restart_chain_verified'] for t in report['trials'])
        shutil.copy2(work / 'clone-race-results.json', output / 'clone-race-results.json')
        (output / 'provenance.json').write_text(json.dumps({
            'commit': COMMIT, 'download_sha256': FILES,
            'python': sys.version, 'scope': report['scope']}, indent=2))
        print('PASS: baseline suite and all 10 cloned-client trials completed.', flush=True)
        print('Share the logs, provenance and results from:', output, flush=True)
        print('Scope: honest durable same-host witness; synthetic data; no independent audit claim.')


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print('REPRODUCTION FAILED:', exc, file=sys.stderr)
        sys.exit(1)
