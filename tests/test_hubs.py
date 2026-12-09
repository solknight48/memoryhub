import shutil


def test_hubs_listing_and_prune(mh, ws, project):
    mh("init", cwd=project, check=0)
    gone = ws["root"] / "gone"
    gone.mkdir()
    mh("init", cwd=gone, check=0)
    shutil.rmtree(gone / ".memoryhub")

    p = mh("hubs", cwd=project, check=0)
    assert str(project / ".memoryhub") in p.stdout
    assert "(missing)" in p.stdout

    p = mh("hubs", "--prune", cwd=project, check=0)
    assert "(missing)" not in p.stdout

    p = mh("hubs", cwd=project, check=0)
    assert "gone" not in p.stdout


def test_hubs_reports_invalid_registry_without_rewriting_it(mh, ws, project):
    registry = ws["home"] / ".config" / "memoryhub" / "hubs.toml"
    registry.parent.mkdir(parents=True)
    invalid = "hubs = [\n"
    registry.write_text(invalid)

    for args in [(), ("--prune",)]:
        p = mh("hubs", *args, cwd=project, check=1)
        assert "invalid hub registry" in p.stderr
        assert str(registry) in p.stderr
        assert "fix the TOML syntax" in p.stderr
        assert "Traceback" not in p.stderr
        assert registry.read_text() == invalid


def test_skill_install(mh, ws, project):
    # a HOME with no agent at all: nothing written, a hint instead
    p = mh("skill", "install", cwd=project, check=0)
    dest = ws["home"] / ".claude" / "skills" / "mh" / "SKILL.md"
    assert not dest.exists()
    assert "no agent detected" in p.stdout

    (ws["home"] / ".claude").mkdir()
    p = mh("skill", "install", cwd=project, check=0)
    assert dest.is_file()
    assert "name: mh" in dest.read_text()
    assert str(dest) in p.stdout
    ui_dest = ws["home"] / ".claude" / "skills" / "mh-ui" / "SKILL.md"
    assert "name: mh-ui" in ui_dest.read_text()  # the one-paragraph map starter
    assert "mh ui --detach" in ui_dest.read_text()
    assert "pi: not detected — skipped" in p.stdout  # no ~/.pi/agent in this HOME

    (ws["home"] / ".pi" / "agent").mkdir(parents=True)
    p = mh("skill", "install", cwd=project, check=0)
    pi_dest = ws["home"] / ".pi" / "agent" / "skills" / "mh" / "SKILL.md"
    assert pi_dest.is_file()
    assert pi_dest.read_text() == dest.read_text()
    assert str(pi_dest) in p.stdout


def test_version_flag(mh, project):
    p = mh("--version", cwd=project, check=0)
    assert p.stdout.startswith("mh ")
    # the path tells a snapshot install from an editable one at a glance
    assert "memoryhub" in p.stdout and "(" in p.stdout
