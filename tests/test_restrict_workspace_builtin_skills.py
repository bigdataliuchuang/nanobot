import asyncio
import importlib.util
from pathlib import Path
import sys
import types


def _load_filesystem_module():
    nanobot_pkg = types.ModuleType("nanobot")
    agent_pkg = types.ModuleType("nanobot.agent")
    tools_pkg = types.ModuleType("nanobot.agent.tools")
    base_pkg = types.ModuleType("nanobot.agent.tools.base")

    class Tool:
        pass

    base_pkg.Tool = Tool
    sys.modules.setdefault("nanobot", nanobot_pkg)
    sys.modules.setdefault("nanobot.agent", agent_pkg)
    sys.modules.setdefault("nanobot.agent.tools", tools_pkg)
    sys.modules["nanobot.agent.tools.base"] = base_pkg

    module_path = Path(__file__).resolve().parents[1] / "nanobot" / "agent" / "tools" / "filesystem.py"
    spec = importlib.util.spec_from_file_location("filesystem_module", module_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


filesystem_module = _load_filesystem_module()
ReadFileTool = filesystem_module.ReadFileTool
WriteFileTool = filesystem_module.WriteFileTool


def test_read_file_allows_builtin_skill_outside_workspace(tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    builtin_root = tmp_path / "builtin-skills"
    skill_file = builtin_root / "demo-skill" / "SKILL.md"
    skill_file.parent.mkdir(parents=True)
    skill_file.write_text("demo content", encoding="utf-8")

    tool = ReadFileTool(
        workspace=workspace,
        allowed_dir=workspace,
        allowed_dirs=[builtin_root],
    )

    result = asyncio.run(tool.execute(str(skill_file)))
    assert result == "demo content"


def test_write_file_still_blocks_builtin_skill_outside_workspace(tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    builtin_root = tmp_path / "builtin-skills"
    skill_file = builtin_root / "demo-skill" / "SKILL.md"
    skill_file.parent.mkdir(parents=True)

    tool = WriteFileTool(
        workspace=workspace,
        allowed_dir=workspace,
    )

    result = asyncio.run(tool.execute(str(skill_file), "new content"))
    assert "outside allowed" in result
