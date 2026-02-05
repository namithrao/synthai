import os
import sys
from pathlib import Path

# Ensure backend is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from synthai.backend.services.discovery.discovery_service import DiscoveryService
from synthai.backend.schemas import PICO

def seed_data():
    hypothesis = "In patients with distal femur fractures, does a dual plate approach or a lateral plate approach lead to faster time to weight bearing?"
    pico = PICO(
        population="distal femur fractures",
        intervention="dual plating",
        comparison="lateral plating",
        outcome="time to weight bearing"
    )
    
    print(f"Seeding test data for hypothesis...")
    discovery = DiscoveryService()
    results = discovery.run_discovery(hypothesis, limit=10, pico=pico)
    
    downloaded = [r[0].pmcid for r in results if r[2]]
    print(f"Successfully seeded {len(downloaded)} papers: {downloaded}")

if __name__ == "__main__":
    seed_data()
