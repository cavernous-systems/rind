import asyncio, os, sys, tempfile
from pathlib import Path
home = Path(tempfile.mkdtemp())
for k, v in {"HOME": home, "XDG_DATA_HOME": home/"data", "XDG_STATE_HOME": home/"state", "XDG_CONFIG_HOME": home/"cfg",
             "XDG_CACHE_HOME": home/"cache"}.items():
    os.environ[k] = str(v)
os.environ.pop("ZDOTDIR", None)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from rind import cli, launcher as L
from rind.app import RindApp

w = home/"w"; w.mkdir()
(w/"go.sh").write_text("#!/bin/sh\necho hi\n"); os.chmod(w/"go.sh", 0o755)
(w/"notes.txt").write_text("hello\n"); os.chmod(w/"notes.txt", 0o755)   # +x like on a FAT drive
(w/"plain.sh").write_text("#!/bin/sh\n")                                 # a script without +x
assert L.is_program(w/"go.sh") and not L.is_program(w/"notes.txt") and not L.is_program(w/"plain.sh")
assert not L.is_program(w)

async def main():
    app = RindApp(w); ran, started = [], []
    app._run_in_terminal = lambda cmd, pause=False: ran.append((cmd, pause))
    app._start = lambda c, what: started.append(c)
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        os.environ["DISPLAY"] = ":0"
        app.open_file(w/"go.sh"); assert ran == [([str(w/"go.sh")], True)], ran
        assert not started
asyncio.run(main())

# shell setup: adds the block once, keeps the user's lines, replaces on re-run
os.environ["SHELL"] = "/bin/bash"
rc = home/".bashrc"; rc.write_text("alias ll='ls -l'\n")
assert not cli.shell_is_set_up()
cli.setup_shell(); cli.setup_shell()
t = rc.read_text()
assert t.startswith("alias ll='ls -l'\n") and t.count(cli.MARK_BEGIN) == 1 and "rind --init bash" in t, t
assert cli.shell_is_set_up()
os.environ["SHELL"] = "/usr/bin/fish"
cli.setup_shell(); assert "rind --init fish" in (home/"cfg/fish/conf.d/rind.fish").read_text()
print("all ok")
