import os
import json
import time
import docker # Ensure 'pip install docker' is done 

# This script follows STEP 4: PROACTIVE DECEPTION DEPLOYMENT [cite: 50]
ALERTS_PATH = "database/alerts.json"
DECEPTION_LOG = "database/deception_events.json"

class VortexDeceptionEngine:
    def __init__(self):
        try:
            # Initialize connection to local Docker engine 
            self.client = docker.from_env()
            print("🐳 Docker Orchestrator Initialized and Ready.")
        except Exception as e:
            print(f"❌ Docker Error: {e}. Ensure Docker Desktop is running.")
            self.client = None

    def trigger_ghost_service(self, attacker_ip, service_type="ssh"):
        """
        On high-alert, the framework instant-spawns a decoy vulnerable service instance[cite: 53, 54, 55].
        """
        if not self.client:
            print("🚫 Deception failed: Docker client not available.")
            return

        container_name = f"ghost_{int(time.time())}"
        # Using Cowrie as the high-interaction SSH decoy [cite: 115]
        image_name = "cowrie/cowrie:latest" if service_type == "ssh" else "nginx:latest"

        print(f"🛡️ DEPLOYING {service_type.upper()} GHOST SERVICE to trap {attacker_ip}...")

        try:
            # STEP 5: ATTACKER CONTAINMENT & OBSERVATION [cite: 65]
            # Attacker is funneled into a decay system for secure interaction capture 
            container = self.client.containers.run(
                image_name,
                detach=True,
                name=container_name,
                labels={"vortex_system": "true", "target_attacker": attacker_ip},
                # Mapping Cowrie's default SSH port [cite: 115]
                ports={'2222/tcp': None} 
            )

            # Log the deployment for Step 7: Command Console [cite: 59, 68]
            deployment_log = {
                "timestamp": time.time(),
                "event": "DECOY_SPAWNED",
                "container_id": container.short_id,
                "target_ip": attacker_ip,
                "decoy_type": service_type,
                "status": "TRAPPING"
            }
            
            with open(DECEPTION_LOG, "a") as f:
                f.write(json.dumps(deployment_log) + "\n")
            
            print(f"✅ Attacker {attacker_ip} contained in container {container.short_id}")

        except Exception as e:
            print(f"❌ Orchestration Error: {e}")

    def monitor_alerts(self):
        print("🕵️ Deception Engine monitoring for high-alert threats...")
        last_processed_line = 0
        
        while True:
            if os.path.exists(ALERTS_PATH):
                with open(ALERTS_PATH, "r") as f:
                    lines = f.readlines()
                    if len(lines) > last_processed_line:
                        for line in lines[last_processed_line:]:
                            try:
                                alert = json.loads(line)
                                # Trigger orchestration based on ML alert [cite: 64, 70]
                                self.trigger_ghost_service(alert['attacker_ip'])
                            except json.JSONDecodeError:
                                continue
                        last_processed_line = len(lines)
            time.sleep(2)

if __name__ == "__main__":
    engine = VortexDeceptionEngine()
    engine.monitor_alerts()