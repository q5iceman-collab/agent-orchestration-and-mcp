"""SDK readiness probe only; not a newsroom business server."""
from mcp.server import MCPServer
from pydantic import BaseModel
server = MCPServer('Newsroom readiness probe')

class ReadinessResult(BaseModel):
    project: str
    ready: bool
    stage: str

@server.tool()
def readiness(project: str) -> ReadinessResult:
    """Confirm typed argument and structured result transport."""
    return ReadinessResult(project=project, ready=True, stage='foundation')

if __name__ == '__main__':
    server.run(transport='stdio')
