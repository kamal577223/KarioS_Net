import docker
import time

class GhostOrchestrator:
    def __init__(self):
        try:
            self.client = docker.from_env()
            print("🐳 Docker Orchestrator Initialized")
        except Exception as e:
            print(f"❌ Docker not found: {e}")

    def deploy_decoy(self, attacker_ip, service_type="ssh"):
        """
        Instantly spawns a containerized decoy (Cowrie or Ghost HTTP).
        """
        container_name = f"ghost_{service_type}_{int(time.time())}"
        
        # Mapping service types to Docker images (Cowrie for SSH)
        image = "cowrie/cowrie:latest" if service_type == "ssh" else "nginx:latest"
        
        try:
            container = self.client.containers.run(
                image,
                detach=True,
                name=container_name,
                ports={'2222/tcp': None}, # Dynamic port mapping
                labels={"attacker_target": attacker_ip, "system": "vortex"}
            )
            print(f"✅ Decoy {container_name} deployed to trap {attacker_ip}")
            return container.id
        except Exception as e:
            print(f"❌ Deployment failed: {e}")
            return None

    def cleanup_decoys(self):
        """Removes all Vortex-related decoys to save resources."""
        containers = self.client.containers.list(filters={"label": "system=vortex"})
        for c in containers:
            c.stop()
            c.remove()
            print(f"🧹 Cleaned up {c.name}")