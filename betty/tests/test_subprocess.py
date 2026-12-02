__lazy_modules__ = {
    "asyncio.subprocess",
    "betty.file",
    "betty.subprocess",
    "betty.test_utils.user.ui",
    "betty.user",
    "pathlib",
    "shutil",
}

from asyncio.subprocess import Process
from pathlib import Path
from shutil import which

import pytest

from betty.file import write
from betty.subprocess import CalledSubprocessError, SubprocessError, run_process
from betty.test_utils.user.ui import StaticUi
from betty.user import Severity


class TestCalledSubprocessError:
    def test___str____minimal(self) -> None:
        code = 9
        command = "betty my-first-command --my-first-argument My-First-Argument"
        sut = CalledSubprocessError(code, command, None, None)
        message = str(sut)
        assert str(code) in message
        assert command in message
        assert "stdout" not in message
        assert "stderr" not in message

    def test___str____full(self) -> None:
        code = 9
        command = "betty my-first-command --my-first-argument My-First-Argument"
        stdout = "Hello, Stdout!"
        stderr = "Hello, Stderr!"
        sut = CalledSubprocessError(code, command, stdout, stderr)
        message = str(sut)
        assert str(code) in message
        assert command in message
        assert f"stdout:\n{stdout}" in message
        assert f"stderr:\n{stderr}" in message


_parameterize_shell = pytest.mark.parametrize("shell", [True, False])


@_parameterize_shell
async def test_run_process__without_errors(shell: bool) -> None:
    process = await run_process(["true"], shell=shell, ui=StaticUi())
    assert isinstance(process, Process)


@_parameterize_shell
async def test_run_process__without_errors_with_debug(
    shell: bool, tmp_path: Path
) -> None:
    await write(
        tmp_path / "process.py",
        """
from sys import stderr

print('Hello, Stdout!')
print('Hello, Stderr!', file=stderr)
""",
    )
    user = StaticUi(severity=Severity.DEBUG)
    await run_process(["python", str(tmp_path / "process.py")], shell=shell, ui=user)
    user.assert_message("stdout:\nHello, Stdout!", Severity.DEBUG)
    user.assert_message("stderr:\nHello, Stderr!", Severity.DEBUG)


@_parameterize_shell
async def test_run_process__with_errors_without_output(
    shell: bool, tmp_path: Path
) -> None:
    user = StaticUi()
    script_path = tmp_path / "test.py"
    python_script = """
import sys
sys.exit(1)"""
    await write(script_path, python_script)
    with pytest.raises(SubprocessError):
        await run_process(
            [which("python"), "-W", "ignore", str(script_path)],  # ty:ignore[invalid-argument-type]
            shell=shell,
            ui=user,
        )
    user.assert_not_message("stdout:\n", Severity.DEBUG)
    user.assert_not_message("stderr:\n", Severity.DEBUG)


@_parameterize_shell
async def test_run_process__with_errors_with_output(
    shell: bool, tmp_path: Path
) -> None:
    user = StaticUi()
    stdout = "Hello, stdout!"
    stderr = "Hello, stderr!"
    script_path = tmp_path / "test.py"
    python_script = f"""
import sys
print("{stdout}")
print("{stderr}", file=sys.stderr)
sys.exit(1)"""
    await write(script_path, python_script)
    with pytest.raises(SubprocessError):
        await run_process(
            [which("python"), "-W", "ignore", str(script_path)],  # ty:ignore[invalid-argument-type]
            shell=shell,
            ui=user,
        )
    user.assert_message(["stdout:", stdout], Severity.DEBUG)
    user.assert_message(["stderr:", stderr], Severity.DEBUG)


@_parameterize_shell
async def test_run_process__with_command_not_found(shell: bool, tmp_path: Path) -> None:
    with pytest.raises(SubprocessError):
        await run_process(["non-existent-command"], shell=shell, ui=StaticUi())
