docker build -t mcp-defense-lab .
docker run --rm --network none --cap-drop ALL --security-opt no-new-privileges mcp-defense-lab
pause
