"""Run-scoped paths, OS isolation, and observable accounting for agent tools."""
from __future__ import annotations

import contextvars
import functools
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

_ACTIVE = contextvars.ContextVar('agent_runtime', default=None)


def active_runtime():
    return _ACTIVE.get()


@dataclass
class AgentRuntime:
    root: Path
    workspace: Path
    data: Path
    skills: Path | None = None
    recorder: Any = None
    sandbox: bool = False
    readable_skills: tuple[Path, ...] = ()
    mounted_inputs: tuple[tuple[Path, Path], ...] = ()

    def __post_init__(self):
        for name in ('root', 'workspace', 'data'):
            setattr(self, name, Path(getattr(self, name)).resolve())
        if self.skills is not None:
            self.skills = Path(self.skills).resolve()
        self.workspace.mkdir(parents=True, exist_ok=True)
        self.data.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def scope(self):
        token = _ACTIVE.set(self)
        try:
            yield
        finally:
            _ACTIVE.reset(token)

    @staticmethod
    def _linux_binary():
        """Find bubblewrap; never fall back to running generated code without isolation."""
        binary = shutil.which("bwrap")
        if not binary:
            raise RuntimeError(
                "Linux isolation requires bubblewrap (bwrap). Install it on the server "
                "and verify that unprivileged user namespaces are permitted."
            )
        return binary

    def _linux_python_command(self, script):
        """Minimal filesystem: runtime libraries + own inputs/skill + writable workspace.

        Host repository, other conditions, .env, user home and dataset pool are absent.
        No read-only mount of the host root. Preserve subprocess inheritance.
        """
        if not self.root.is_absolute() or self.root == Path("/"):
            raise RuntimeError("An isolated runtime must have a private absolute root.")
        if not (self.workspace.is_relative_to(self.root)
                and self.data.is_relative_to(self.root)
                and (self.skills is None or self.skills.is_relative_to(self.root))):
            raise RuntimeError("Workspace, inputs and skills must belong to the private run.")
        if not Path(script).resolve().is_relative_to(self.workspace):
            raise RuntimeError("Executable script must be inside the isolated workspace.")

        prefix = Path(sys.prefix).resolve()
        if self.root.is_relative_to(prefix) or prefix.is_relative_to(self.root):
            raise RuntimeError("Run root must not overlap the Python environment.")
        private_tmp = self.workspace / "_tmp"
        private_tmp.mkdir(parents=True, exist_ok=True)
        cmd = [self._linux_binary(), "--die-with-parent",
               "--unshare-user", "--unshare-pid", "--unshare-ipc",
               "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp",
               "--clearenv",
               "--setenv", "PATH", str(prefix / "bin") + ":/usr/bin:/bin",
               "--setenv", "LANG", os.environ.get("LANG", "C.UTF-8"),
               "--setenv", "AGENT_PROJECT_ROOT", str(self.root),
               "--setenv", "AGENT_WORKSPACE", str(self.workspace),
               "--setenv", "AGENT_DATA_DIR", str(self.data),
               "--setenv", "PYTHONDONTWRITEBYTECODE", "1",
               "--setenv", "MPLBACKEND", "Agg",
               "--setenv", "HOME", str(private_tmp),
               "--setenv", "TMPDIR", str(private_tmp),
               "--setenv", "MPLCONFIGDIR", str(private_tmp / "matplotlib"),
               "--setenv", "XDG_CACHE_HOME", str(private_tmp / "cache")]
        # These are distribution-specific *resource locations*, not credentials.
        for key in ("GDAL_DATA", "PROJ_DATA", "PROJ_LIB", "GDAL_DRIVER_PATH", "LD_LIBRARY_PATH"):
            val = os.environ.get(key)
            if val and all(Path(part).resolve().is_relative_to(prefix)
                           for part in val.split(os.pathsep) if part):
                cmd.extend(["--setenv", key, val])

        # Minimal standard system libraries/binaries. The Python/conda prefix is
        # read-only and never includes project data or agent workspaces.
        for path in ("/usr", "/bin", "/sbin", "/lib", "/lib64", "/lib32", "/etc/ssl",
                     "/etc/pki", "/etc/alternatives", "/etc/resolv.conf",
                     "/etc/hosts", "/etc/nsswitch.conf", "/etc/localtime"):
            candidate = Path(path)
            if candidate.is_symlink():
                cmd.extend(["--symlink", os.readlink(path), path])
            elif candidate.exists():
                cmd.extend(["--ro-bind", path, path])
        cmd.extend(["--ro-bind", str(prefix), str(prefix)])
        # Some Conda interpreters use a separate shared package-store directory.
        # Such environments must be made self-contained; never mount the user's
        # full home or /bigdata, which could expose other agents' files.
        cmd.extend(["--ro-bind", str(self.data), str(self.data)])
        for source, target in self.mounted_inputs:
            source, target = Path(source).resolve(), Path(target)
            if (not source.is_file() or not target.is_file() or target.is_symlink()
                    or not target.resolve().is_relative_to(self.data)
                    or source.is_relative_to(self.root)):
                raise RuntimeError("Invalid read-only task file mount.")
            cmd.extend(["--ro-bind", str(source), str(target)])
        for skill in self.readable_skills:
            resolved = Path(skill).resolve()
            if self.skills is None or not resolved.is_relative_to(self.skills) or not resolved.is_file():
                raise RuntimeError("Only a selected skill inside this run may be mounted.")
            cmd.extend(["--ro-bind", str(resolved), str(resolved)])
        cmd.extend(["--bind", str(self.workspace), str(self.workspace),
                    "--chdir", str(self.workspace),
                    "--setenv", "HOME", str(self.workspace / "_tmp"),
                    "--setenv", "TMPDIR", str(self.workspace / "_tmp"),
                    "--setenv", "XDG_CACHE_HOME", str(self.workspace / "_tmp" / "cache"),
                    "--", sys.executable, str(script)])
        return cmd

    def python_command(self, script):
        if not self.sandbox:
            return [sys.executable, str(script)]
        if sys.platform.startswith("linux"):
            return self._linux_python_command(script)
        if self.mounted_inputs:
            raise RuntimeError("Large-file bind inputs currently require the Linux sandbox.")
        if sys.platform != 'darwin' or not Path('/usr/bin/sandbox-exec').exists():
            raise RuntimeError('No supported OS isolation backend available; refusing unrestricted execution.')
        if not any(self.root.is_relative_to(p) for p in (Path('/Users'), Path('/private/tmp'), Path('/private/var/folders'))):
            raise RuntimeError('Isolated run roots must be in a user directory or private temporary storage.')
        # Resolve paths to prevent granting access through a symlink to a parent.
        read_roots = [Path('/System'), Path('/usr'), Path('/bin'), Path('/sbin'),
                      Path('/private/etc'), Path('/dev'), Path('/Library'),
                      Path('/private/var/db/dyld'), Path('/private/preboot'),
                      Path(sys.prefix).resolve().parents[1], Path(sys.prefix).resolve(),
                      self.workspace, self.data]
        def sub(path):
            return '(subpath ' + json.dumps(str(path.resolve())) + ')'
        protected = [Path('/Users'), Path('/Volumes'), Path('/Applications'),
                     Path('/private/tmp'), Path('/private/var/folders'),
                     Path('/private/var/root'), Path('/opt'), Path('/home'),
                     Path('/mnt'), Path('/Network'), Path('/cores')]
        profile = '(version 1)(allow default)(deny file-write*)'
        profile += '(deny file-read* ' + ' '.join(sub(p) for p in protected) + ')'
        profile += '(allow file-read* ' + ' '.join(sub(p) for p in read_roots) + ')'
        if self.readable_skills:
            profile += '(allow file-read* ' + ' '.join('(literal '+json.dumps(str(p.resolve()))+')' for p in self.readable_skills) + ')'
        profile += '(allow file-write* ' + sub(self.workspace) + ' (literal "/dev/null") (literal "/dev/tty"))'
        return ['/usr/bin/sandbox-exec', '-p', profile, sys.executable, str(script)]


def scoped(method):
    @functools.wraps(method)
    def wrapped(self, *args, **kwargs):
        runtime = getattr(self, 'runtime', None)
        if runtime is None:
            return method(self, *args, **kwargs)
        with runtime.scope():
            return method(self, *args, **kwargs)
    return wrapped


def observed_tool(function):
    @functools.wraps(function)
    def wrapped(*args, **kwargs):
        runtime = active_runtime()
        recorder = runtime.recorder if runtime else None
        started = time.monotonic()
        try:
            result = function(*args, **kwargs)
        except Exception as exc:
            if recorder:
                recorder.emit('tool', name=function.__name__, arguments={'args':args, 'kwargs':kwargs},
                              result={'ok':False, 'error':str(exc)}, seconds=time.monotonic()-started)
            raise
        if recorder:
            recorder.emit('tool', name=function.__name__, arguments={'args':args, 'kwargs':kwargs},
                          result=result, seconds=time.monotonic()-started)
        return result
    return wrapped


class Recorder:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.events = []
        self.lock = threading.Lock()
        self.seen = set()
        self.secrets = [v for k,v in os.environ.items() if any(x in k.upper() for x in ('API_KEY','TOKEN','SECRET','PASSWORD')) and len(v)>5]

    def clean(self, value):
        if hasattr(value, 'model_dump'):
            value = value.model_dump(mode='json')
        if isinstance(value, dict):
            return {k:self.clean(v) for k,v in value.items() if k not in {'reasoning','encrypted_content','runtime','recorder'}}
        if isinstance(value, (tuple,list)):
            return [self.clean(v) for v in value if not (isinstance(v,dict) and v.get('type')=='reasoning')]
        if isinstance(value, str):
            for secret in self.secrets:
                value = value.replace(secret, '[REDACTED]')
            return re.sub(r'keen_[A-Za-z0-9_]+', '[REDACTED]', value)
        if value is None or isinstance(value,(bool,int,float)):
            return value
        return self.clean(str(value))

    def emit(self, kind, **data):
        event = self.clean({'kind':kind, **data})
        with self.lock:
            self.events.append(event)
            with self.path.open('a', encoding='utf-8') as stream:
                stream.write(json.dumps(event, default=str, ensure_ascii=False)+'\n')

    def response(self, response, started, role):
        rid = getattr(response, 'id', None)
        with self.lock:
            if rid and rid in self.seen:
                return
            if rid:
                self.seen.add(rid)
        usage = getattr(response, 'usage', None)
        usage = usage.model_dump() if hasattr(usage, 'model_dump') else usage
        self.emit('llm_response', response_id=rid, role=role, usage=usage,
                  seconds=time.monotonic()-started, status=getattr(response,'status',None),
                  output=[x.model_dump(mode='json') if hasattr(x,'model_dump') else x
                          for x in getattr(response,'output',[]) if getattr(x,'type',None) != 'reasoning'])

    def metrics(self, seconds):
        responses = [e for e in self.events if e['kind']=='llm_response']
        calls = [e for e in self.events if e['kind']=='llm_start']
        known = [e['usage'] for e in responses if e.get('usage') is not None]
        complete = len(known)==len(calls)
        inputs = sum(u.get('input_tokens',0) or 0 for u in known)
        outputs = sum(u.get('output_tokens',0) or 0 for u in known)
        tools = [e for e in self.events if e['kind']=='tool']
        return {'input_tokens':inputs if complete else None, 'output_tokens':outputs if complete else None,
                'total_tokens':inputs+outputs if complete else None,
                'known_input_tokens':inputs, 'known_output_tokens':outputs,
                'usage_complete':complete, 'llm_calls':len(calls), 'tool_calls':len(tools),
                'failed_tool_calls':sum(not e['result'].get('ok',True) for e in tools),
                'retries':0, 'total_runtime_seconds':seconds,
                'llm_runtime_seconds':sum(e.get('seconds',0) for e in responses + [x for x in self.events if x['kind']=='llm_error']),
                'tool_runtime_seconds':sum(e['seconds'] for e in tools),
                'search_usage':[e['result']['usage'] for e in tools if e['name']=='web_search' and e['result'].get('usage')]}


class RecordedResponses:
    def __init__(self, responses, recorder, role):
        self.responses, self.recorder, self.role = responses, recorder, role

    def create(self, **kwargs):
        start = time.monotonic()
        r = self.recorder
        r.emit('llm_start', role=self.role, model=kwargs.get('model'), instructions=kwargs.get('instructions'), input=kwargs.get('input'))
        try:
            result = self.responses.create(**kwargs)
        except Exception as exc:
            r.emit('llm_error', role=self.role, error=str(exc), seconds=time.monotonic()-start)
            raise
        if not kwargs.get('stream'):
            r.response(result,start,self.role)
            return result
        def stream():
            completed = False
            try:
                for event in result:
                    response = getattr(event,'response',None)
                    if response is not None and getattr(event,'type',None) in {'response.completed','response.incomplete','response.failed'}:
                        r.response(response,start,self.role)
                        completed = True
                    yield event
            except Exception as exc:
                r.emit('llm_error', role=self.role, error=str(exc), seconds=time.monotonic()-start)
                raise
            finally:
                result.close()
                if not completed:
                    r.emit('llm_unfinished', role=self.role)
        return stream()


def instrument_client(client, recorder, role):
    if recorder:
        client.responses = RecordedResponses(client.responses, recorder, role)
    return client
