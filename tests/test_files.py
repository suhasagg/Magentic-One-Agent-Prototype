import pytest,tempfile
from magentic.tools.files import FileTool
@pytest.mark.asyncio
async def test_workspace_escape():
 f=FileTool(tempfile.mkdtemp())
 with pytest.raises(PermissionError):await f.read({"path":"../../etc/passwd"})
