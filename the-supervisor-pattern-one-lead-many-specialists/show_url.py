"""Find the public address of the quick tunnel in its log.

Run it after: docker compose -f online.yaml up -d --build --wait
"""
import re
import subprocess
import time

for _ in range(30):  # the tunnel needs a few seconds to get its address
    log = subprocess.run(["docker", "compose", "-f", "online.yaml", "logs", "tunnel"],
                         capture_output=True, text=True).stdout
    log = log.split("Requesting new quick Tunnel")[-1]  # only the latest start counts
    found = re.findall(r"https://(?!api\.)[a-z0-9-]+\.trycloudflare\.com", log)
    if found:
        print("Your server is online at:")
        print(f"  {found[-1]}/mcp")
        break
    if "status 429" in log:
        print("Cloudflare is not giving out new quick tunnels right now (429).")
        print("Wait a few minutes, then: docker compose -f online.yaml up -d --wait")
        break
    time.sleep(1)
else:
    print("No tunnel address yet. Check: docker compose -f online.yaml logs tunnel")
